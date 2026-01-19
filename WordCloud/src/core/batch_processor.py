"""批量处理器核心"""

import queue
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from ..core.text_processor import TextProcessor
from ..core.visualizer import Visualizer
from ..core.config import VisualizationType
from ..model.batch_config import BatchConfig
from ..model.file_item import FileItem
from ..model.process_state import ProcessState
from ..model.processing_result import BatchSummary, ProcessingResult
from ..model.progress_message import ProgressMessage, MessageType
from ..utils.batch_file_utils import read_text_file_safe, ensure_directory
from ..utils.time_estimator import TimeEstimator
from ..utils.batch_logger import BatchLogger


class BatchProcessor:
    """批量处理协调器

    职责:
    - 协调整个批量处理流程
    - 管理工作线程
    - 处理取消请求
    - 生成处理摘要
    """

    def __init__(self, config: BatchConfig, progress_queue: queue.Queue) -> None:
        """初始化批量处理器

        Args:
            config: 批量处理配置
            progress_queue: 进度更新队列（线程安全）
        """
        self.config = config
        self.progress_queue = progress_queue
        self._cancel_event = threading.Event()
        self._worker_thread: Optional[threading.Thread] = None
        self._results: List[ProcessingResult] = []

    def process_files(self, file_items: List[FileItem]) -> BatchSummary:
        """同步处理文件列表（阻塞）

        Args:
            file_items: 待处理的文件列表

        Returns:
            BatchSummary: 处理摘要

        Raises:
            ValueError: 如果 file_items 为空
        """
        if not file_items:
            raise ValueError("文件列表为空")

        # 初始化
        self._cancel_event.clear()
        self._results = []
        start_time = datetime.now()
        logger = BatchLogger(self.config.log_dir)
        estimator = TimeEstimator(len(file_items))

        # 创建日志文件
        if self.config.enable_logging:
            logger.create_log_file()
            logger.write_header(self.config, len(file_items), start_time)

        # 确保输出目录存在
        ensure_directory(self.config.output_dir)

        # 处理文件
        for index, item in enumerate(file_items):
            if self._cancel_event.is_set():
                # 取消处理
                self._cleanup_partial_results()
                break

            # 更新状态
            item.state = ProcessState.PROCESSING
            self.progress_queue.put(ProgressMessage.start(index, item.file_name))

            # 写入日志
            if self.config.enable_logging:
                logger.write_file_start(index + 1, len(file_items), item)

            # 处理单个文件
            result = self._process_single_file(item)
            self._results.append(result)

            # 更新状态
            if result.success:
                item.state = ProcessState.SUCCESS
                item.output_path = result.output_path
                item.duration = result.duration
                estimator.add_completion(result.duration)
                self.progress_queue.put(ProgressMessage.success(
                    index, item.file_name, result.output_path, result.duration
                ))
                if self.config.enable_logging:
                    logger.write_file_success(index + 1, item, result.duration)
            else:
                item.state = ProcessState.FAILED
                item.error_message = result.error
                self.progress_queue.put(ProgressMessage.failed(
                    index, item.file_name, result.error or "未知错误"
                ))
                if self.config.enable_logging:
                    logger.write_file_failure(index + 1, item, result.error or "未知错误")

            # 发送进度更新（带 ETA）
            eta = estimator.get_eta()
            progress = int((index + 1) / len(file_items) * 100)
            if eta:
                self.progress_queue.put(ProgressMessage.progress(
                    index, item.file_name, progress, eta
                ))

        # 生成摘要
        end_time = datetime.now()
        summary = BatchSummary(
            total_files=len(file_items),
            success_count=sum(1 for r in self._results if r.success),
            failed_count=sum(1 for r in self._results if not r.success),
            total_duration=(end_time - start_time).total_seconds(),
            start_time=start_time,
            end_time=end_time,
            results=self._results
        )

        # 写入日志摘要
        if self.config.enable_logging:
            logger.write_summary(summary)
            logger.close()

        # 发送完成消息
        self.progress_queue.put(ProgressMessage.complete())

        return summary

    def process_files_async(self, file_items: List[FileItem]) -> threading.Thread:
        """异步处理文件列表

        Args:
            file_items: 待处理的文件列表

        Returns:
            threading.Thread: 工作线程
        """
        if not file_items:
            raise ValueError("文件列表为空")

        if self._worker_thread and self._worker_thread.is_alive():
            raise RuntimeError("已有处理任务在运行")

        def worker():
            self.process_files(file_items)

        self._worker_thread = threading.Thread(target=worker, daemon=True)
        self._worker_thread.start()
        return self._worker_thread

    def cancel(self) -> None:
        """请求取消处理

        注意:
        - 取消不是立即的，等待当前文件处理完成
        - 取消后会清理已生成的图片
        """
        self._cancel_event.set()

    def is_running(self) -> bool:
        """检查是否正在处理

        Returns:
            bool: True 如果正在处理
        """
        return self._worker_thread and self._worker_thread.is_alive()

    def get_progress(self) -> tuple:
        """获取当前进度

        Returns:
            Tuple[int, int]: (已完成数, 总数)
        """
        completed = len(self._results)
        return (completed, completed)

    def _process_single_file(self, item: FileItem) -> ProcessingResult:
        """处理单个文件

        Args:
            item: 文件项

        Returns:
            ProcessingResult: 处理结果
        """
        start = time.time()
        output_path = None

        try:
            # 读取文件
            success, content, error = read_text_file_safe(item.path)
            if not success:
                return ProcessingResult(
                    file_item=item,
                    success=False,
                    error=error,
                    duration=time.time() - start
                )

            # 检查内容
            if not content.strip():
                return ProcessingResult(
                    file_item=item,
                    success=False,
                    error="文件内容为空",
                    duration=time.time() - start
                )

            # 处理文本
            processor = TextProcessor(self.config.base_config.processing)
            word_freq = processor.process_text(content)

            if not word_freq:
                return ProcessingResult(
                    file_item=item,
                    success=False,
                    error="没有找到有效词条",
                    duration=time.time() - start
                )

            # 生成词云
            visualizer = Visualizer(self.config.base_config.visualization)
            output_path = self.config.get_output_path(item.path)

            visualizer.generate(
                word_freq,
                VisualizationType.WORD_CLOUD,
                str(output_path)
            )

            return ProcessingResult(
                file_item=item,
                success=True,
                duration=time.time() - start,
                output_path=output_path
            )

        except Exception as e:
            return ProcessingResult(
                file_item=item,
                success=False,
                error=str(e),
                duration=time.time() - start
            )

    def _cleanup_partial_results(self) -> None:
        """清理已生成的图片"""
        for result in self._results:
            if result.success and result.output_path and result.output_path.exists():
                try:
                    result.output_path.unlink()
                except Exception:
                    pass  # 忽略删除失败
