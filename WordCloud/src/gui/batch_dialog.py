"""批量处理对话框"""

import queue
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from typing import List, Optional, Callable

from ..core.batch_processor import BatchProcessor
from ..core.config import AppConfig, ColorScheme
from ..model.batch_config import BatchConfig
from ..model.color_mode import ColorMode
from ..model.file_item import FileItem
from ..model.file_list_model import FileListModel
from ..model.message_type import MessageType
from ..model.process_state import ProcessState
from ..model.progress_message import ProgressMessage
from ..model.processing_result import BatchSummary
from ..utils.batch_file_utils import validate_text_file


class BatchDialog:
    """批量处理对话框

    职责:
    - 显示批量处理界面
    - 处理用户交互
    - 更新进度显示
    - 管理批量处理器
    """

    def __init__(self, parent: tk.Tk, base_config: AppConfig) -> None:
        """初始化对话框

        Args:
            parent: 父窗口
            base_config: 主窗口的当前配置
        """
        self.parent = parent
        self.base_config = base_config

        # 数据模型
        self.file_list_model = FileListModel()
        self.batch_config = BatchConfig(base_config=base_config)
        self.progress_queue = queue.Queue()
        self.processor: Optional[BatchProcessor] = None
        self.estimator = None

        # UI 变量
        self.color_mode_var = tk.StringVar(value=ColorMode.UNIFIED.value)
        self.unified_color_var = tk.StringVar(value=ColorScheme.DEFAULT.value)

        # 构建对话框
        self._setup_dialog()

    def _setup_dialog(self) -> None:
        """构建对话框"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("批量词云生成")
        self.dialog.geometry("800x600")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()

        # 主框架
        main_frame = ttk.Frame(self.dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 配置网格权重
        self.dialog.columnconfigure(0, weight=1)
        self.dialog.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)

        # 创建各个区域
        self._create_file_section(main_frame)
        self._create_color_section(main_frame)
        self._create_list_section(main_frame)
        self._create_progress_section(main_frame)
        self._create_button_section(main_frame)

        # 启动进度轮询
        self._poll_progress()

    def _create_file_section(self, parent: ttk.Frame) -> None:
        """创建文件选择区域"""
        frame = ttk.LabelFrame(parent, text="文件选择", padding="10")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # 添加文件按钮
        ttk.Button(frame, text="添加文件", command=self._on_add_files).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(frame, text="移除选中", command=self._on_remove_files).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame, text="清空列表", command=self._on_clear).pack(side=tk.LEFT, padx=5)

        frame.columnconfigure(0, weight=1)

    def _create_color_section(self, parent: ttk.Frame) -> None:
        """创建配色配置区域"""
        frame = ttk.LabelFrame(parent, text="配色方案", padding="10")
        frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # 配色模式选择
        mode_frame = ttk.Frame(frame)
        mode_frame.pack(fill=tk.X)

        ttk.Radiobutton(
            mode_frame, text="统一配色", variable=self.color_mode_var,
            value=ColorMode.UNIFIED.value, command=self._on_color_mode_change
        ).pack(side=tk.LEFT, padx=(0, 20))

        ttk.Radiobutton(
            mode_frame, text="独立配色", variable=self.color_mode_var,
            value=ColorMode.INDIVIDUAL.value, command=self._on_color_mode_change
        ).pack(side=tk.LEFT)

        # 统一配色选择器
        self.unified_color_frame = ttk.Frame(frame)
        self.unified_color_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Label(self.unified_color_frame, text="统一配色:").pack(side=tk.LEFT, padx=(0, 5))

        color_combo = ttk.Combobox(
            self.unified_color_frame, textvariable=self.unified_color_var,
            values=[cs.value for cs in ColorScheme], state="readonly", width=15
        )
        color_combo.pack(side=tk.LEFT)

        frame.columnconfigure(0, weight=1)

    def _create_list_section(self, parent: ttk.Frame) -> None:
        """创建文件列表区域"""
        frame = ttk.LabelFrame(parent, text="文件列表", padding="10")
        frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # 创建 Treeview
        columns = ("name", "size", "color", "status")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=10)

        self.tree.heading("name", text="文件名")
        self.tree.heading("size", text="大小")
        self.tree.heading("color", text="配色")
        self.tree.heading("status", text="状态")

        self.tree.column("name", width=300)
        self.tree.column("size", width=100)
        self.tree.column("color", width=100)
        self.tree.column("status", width=150)

        # 滚动条
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        frame.columnconfigure(0, weight=1)

    def _create_progress_section(self, parent: ttk.Frame) -> None:
        """创建进度显示区域"""
        frame = ttk.LabelFrame(parent, text="处理进度", padding="10")
        frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # 当前文件
        self.current_file_label = ttk.Label(frame, text="准备就绪")
        self.current_file_label.pack(anchor=tk.W, pady=(0, 5))

        # 进度条
        self.progress_bar = ttk.Progressbar(frame, mode="determinate")
        self.progress_bar.pack(fill=tk.X, pady=(0, 5))

        # 统计信息
        self.stats_label = ttk.Label(frame, text="")
        self.stats_label.pack(anchor=tk.W)

        frame.columnconfigure(0, weight=1)

    def _create_button_section(self, parent: ttk.Frame) -> None:
        """创建控制按钮区域"""
        frame = ttk.Frame(parent)
        frame.grid(row=4, column=0, pady=10)

        self.start_button = ttk.Button(frame, text="开始处理", command=self._on_start_click)
        self.start_button.pack(side=tk.LEFT, padx=5)

        self.cancel_button = ttk.Button(frame, text="取消", command=self._on_cancel_click, state=tk.DISABLED)
        self.cancel_button.pack(side=tk.LEFT, padx=5)

        ttk.Button(frame, text="打开输出目录", command=self._on_open_dir).pack(side=tk.LEFT, padx=5)

        self.retry_button = ttk.Button(frame, text="重试失败", command=self._on_retry_failed, state=tk.DISABLED)
        self.retry_button.pack(side=tk.LEFT, padx=5)

        ttk.Button(frame, text="关闭", command=self._on_close).pack(side=tk.LEFT, padx=5)

    # 事件处理方法
    def _on_add_files(self) -> None:
        """处理添加文件"""
        filepaths = filedialog.askopenfilenames(
            title="选择文本文件",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")]
        )

        if filepaths:
            paths = [Path(fp) for fp in filepaths]
            added, skipped = self.file_list_model.add_files(paths)

            if added > 0:
                self._refresh_file_list()

            if skipped > 0:
                messagebox.showinfo("提示", f"已添加 {added} 个文件，跳过 {skipped} 个重复/无效文件")

    def _on_remove_files(self) -> None:
        """处理移除选中"""
        selection = self.tree.selection()
        if not selection:
            return

        indices = [int(self.tree.index(item)) for item in selection]
        self.file_list_model.remove_files(indices)
        self._refresh_file_list()

    def _on_clear(self) -> None:
        """处理清空列表"""
        if self.file_list_model.count == 0:
            return

        if messagebox.askyesno("确认", "确定要清空文件列表吗？"):
            self.file_list_model.clear()
            self._refresh_file_list()

    def _on_color_mode_change(self) -> None:
        """处理配色模式切换"""
        if self.color_mode_var.get() == ColorMode.UNIFIED.value:
            self.unified_color_frame.pack(fill=tk.X, pady=(10, 0))
        else:
            self.unified_color_frame.pack_forget()

    def _on_start_click(self) -> None:
        """处理开始处理"""
        if self.file_list_model.count == 0:
            messagebox.showwarning("警告", "请先添加文件")
            return

        # 更新配置
        self.batch_config.color_mode = ColorMode(self.color_mode_var.get())
        self.batch_config.unified_color = ColorScheme(self.unified_color_var.get())

        # 创建处理器
        self.processor = BatchProcessor(self.batch_config, self.progress_queue)

        # 获取文件列表
        file_items = self.file_list_model.get_all()

        # 更新按钮状态
        self.start_button.config(state=tk.DISABLED)
        self.cancel_button.config(state=tk.NORMAL)

        # 开始处理
        try:
            self.processor.process_files_async(file_items)
        except Exception as e:
            messagebox.showerror("错误", f"启动处理失败: {str(e)}")
            self.start_button.config(state=tk.NORMAL)
            self.cancel_button.config(state=tk.DISABLED)

    def _on_cancel_click(self) -> None:
        """处理取消"""
        if messagebox.askyesno("确认", "确定要取消处理吗？已生成的图片将被删除。"):
            if self.processor:
                self.processor.cancel()

    def _on_open_dir(self) -> None:
        """处理打开输出目录"""
        output_dir = self.batch_config.output_dir
        if not output_dir.exists():
            output_dir.mkdir(parents=True, exist_ok=True)

        import subprocess
        subprocess.Popen(f'explorer "{output_dir.absolute()}"')

    def _on_retry_failed(self) -> None:
        """处理重试失败文件"""
        # TODO: 实现重试逻辑
        messagebox.showinfo("提示", "重试功能待实现")

    def _on_close(self) -> None:
        """处理关闭"""
        if self.processor and self.processor.is_running():
            if not messagebox.askyesno("确认", "处理正在进行中，确定要关闭吗？"):
                return
            self.processor.cancel()

        self.dialog.destroy()

    def _refresh_file_list(self) -> None:
        """刷新文件列表显示"""
        # 清空现有项
        for item in self.tree.get_children():
            self.tree.delete(item)

        # 添加文件项
        for item in self.file_list_model.get_all():
            self.tree.insert("", "end", values=(
                item.display_name,
                item.size_formatted,
                item.color_scheme.value,
                item.status_text
            ))

    def _poll_progress(self) -> None:
        """轮询进度更新"""
        try:
            while True:
                msg = self.progress_queue.get_nowait()
                self._handle_progress_message(msg)
        except queue.Empty:
            pass

        # 继续轮询
        self.dialog.after(100, self._poll_progress)

    def _handle_progress_message(self, msg: ProgressMessage) -> None:
        """处理进度消息"""
        if msg.type == MessageType.START:
            self.current_file_label.config(text=f"正在处理: {msg.file_name}")
        elif msg.type == MessageType.PROGRESS:
            self.progress_bar["value"] = msg.progress
            if msg.eta:
                from ..utils.time_estimator import TimeEstimator
                self.stats_label.config(text=f"预计剩余: {TimeEstimator(0).format_eta(msg.eta)}")
        elif msg.type == MessageType.SUCCESS:
            self._refresh_file_list()
        elif msg.type == MessageType.FAILED:
            self._refresh_file_list()
        elif msg.type == MessageType.COMPLETE:
            self._on_processing_complete()

    def _on_processing_complete(self) -> None:
        """处理完成"""
        self.start_button.config(state=tk.NORMAL)
        self.cancel_button.config(state=tk.DISABLED)

        # 检查是否有失败
        failed = [item for item in self.file_list_model.get_all() if item.state == ProcessState.FAILED]
        if failed:
            self.retry_button.config(state=tk.NORMAL)
            messagebox.showinfo("完成", f"处理完成！成功: {self.file_list_model.count - len(failed)}, 失败: {len(failed)}")
        else:
            messagebox.showinfo("完成", f"处理完成！共处理 {self.file_list_model.count} 个文件")

        self.current_file_label.config(text="处理完成")

    def show(self) -> None:
        """显示对话框（模态）"""
        self.dialog.wait_window()

    def get_selected_files(self) -> List[FileItem]:
        """获取用户选择的文件列表

        Returns:
            List[FileItem]: 文件列表
        """
        return self.file_list_model.get_all()

    def get_batch_config(self) -> BatchConfig:
        """获取批量处理配置

        Returns:
            BatchConfig: 用户配置的批量参数
        """
        return self.batch_config
