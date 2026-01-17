"""批量处理日志工具"""

from datetime import datetime
from pathlib import Path

from ..model.batch_config import BatchConfig
from ..model.file_item import FileItem
from ..model.processing_result import BatchSummary


class BatchLogger:
    """批量处理日志工具

    职责:
    - 创建日志文件
    - 写入处理过程
    - 生成摘要
    """

    def __init__(self, log_dir: Path) -> None:
        """初始化日志器

        Args:
            log_dir: 日志目录
        """
        self.log_dir = log_dir
        self.log_file: Path = None
        self.file_handle = None

    def create_log_file(self) -> Path:
        """创建新的日志文件

        Returns:
            Path: 日志文件路径

        注意:
        - 文件名包含时间戳
        - 自动创建目录
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.log_file = self.log_dir / f"batch_log_{timestamp}.txt"

        # 确保目录存在
        self.log_dir.mkdir(parents=True, exist_ok=True)

        # 打开文件
        self.file_handle = open(self.log_file, 'w', encoding='utf-8')

        return self.log_file

    def write_header(self, config: BatchConfig, file_count: int,
                     start_time: datetime) -> None:
        """写入日志头部

        Args:
            config: 批量配置
            file_count: 文件数量
            start_time: 开始时间
        """
        if not self.file_handle:
            return

        lines = [
            "=" * 80,
            "                    批量词云生成处理日志",
            "=" * 80,
            "",
            f"开始时间: {start_time.strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "配置信息:",
            f"  - 配色模式: {config.color_mode.value}",
            f"  - 辟色方案: {config.unified_color.value}",
            f"  - 输出目录: {config.output_dir}",
            f"  - 待处理文件数: {file_count}",
            "",
            "-" * 80,
            "",
        ]

        self.file_handle.write("\n".join(lines))
        self.file_handle.flush()

    def write_file_start(self, index: int, total: int,
                        file_item: FileItem) -> None:
        """写入文件开始处理

        Args:
            index: 当前索引（从1开始）
            total: 总文件数
            file_item: 文件项
        """
        if not self.file_handle:
            return

        lines = [
            f"[{index}/{total}] 开始处理: {file_item.path.name}",
            f"  文件大小: {file_item.size_formatted}",
            f"  配色方案: {file_item.color_scheme.value}",
        ]

        self.file_handle.write("\n".join(lines) + "\n")
        self.file_handle.flush()

    def write_file_success(self, index: int, file_item: FileItem,
                          duration: float) -> None:
        """写入文件处理成功

        Args:
            index: 文件索引
            file_item: 文件项
            duration: 处理耗时
        """
        if not self.file_handle:
            return

        output_name = file_item.output_path.name if file_item.output_path else "未知"
        line = f"  ✓ 成功 - 耗时: {duration:.1f}秒 - {output_name}\n"
        self.file_handle.write(line)
        self.file_handle.flush()

    def write_file_failure(self, index: int, file_item: FileItem,
                          error: str) -> None:
        """写入文件处理失败

        Args:
            index: 文件索引
            file_item: 文件项
            error: 错误信息
        """
        if not self.file_handle:
            return

        line = f"  ✗ 失败 - {error}\n"
        self.file_handle.write(line)
        self.file_handle.flush()

    def write_summary(self, summary: BatchSummary) -> None:
        """写入处理摘要

        Args:
            summary: 处理摘要
        """
        if not self.file_handle:
            return

        lines = [
            "",
            "-" * 80,
            summary.to_summary_text(),
            "=" * 80,
            "",
        ]

        self.file_handle.write("\n".join(lines))
        self.file_handle.flush()

    def close(self) -> None:
        """关闭日志文件"""
        if self.file_handle:
            self.file_handle.close()
            self.file_handle = None
