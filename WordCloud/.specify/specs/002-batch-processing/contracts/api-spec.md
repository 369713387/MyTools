# API Contracts

## Overview

本文档定义批量处理功能的内部 API 契约。

---

## BatchProcessor API

### 类定义

```python
class BatchProcessor:
    """批量处理协调器

    职责:
    - 协调整个批量处理流程
    - 管理工作线程
    - 处理取消请求
    - 生成处理摘要
    """

    def __init__(self, config: BatchConfig, progress_queue: Queue) -> None:
        """初始化批量处理器

        Args:
            config: 批量处理配置
            progress_queue: 进度更新队列（线程安全）
        """

    def process_files(self, file_items: List[FileItem]) -> BatchSummary:
        """同步处理文件列表（阻塞）

        Args:
            file_items: 待处理的文件列表

        Returns:
            BatchSummary: 处理摘要

        Raises:
            ValueError: 如果 file_items 为空
            RuntimeError: 如果已经在处理中
        """

    def process_files_async(self, file_items: List[FileItem]) -> threading.Thread:
        """异步处理文件列表

        Args:
            file_items: 待处理的文件列表

        Returns:
            threading.Thread: 工作线程

        Raises:
            ValueError: 如果 file_items 为空
            RuntimeError: 如果已经在处理中
        """

    def cancel(self) -> None:
        """请求取消处理

        注意:
        - 取消不是立即的，等待当前文件处理完成
        - 取消后会清理已生成的图片
        """

    def is_running(self) -> bool:
        """检查是否正在处理

        Returns:
            bool: True 如果正在处理
        """

    def get_progress(self) -> Tuple[int, int]:
        """获取当前进度

        Returns:
            Tuple[int, int]: (已完成数, 总数)
        """
```

### 使用示例

```python
# 创建配置
config = BatchConfig(
    color_mode=ColorMode.UNIFIED,
    unified_color=ColorScheme.WARM,
    output_dir=Path("outputs/batch"),
    base_config=current_app_config
)

# 创建进度队列
progress_queue = queue.Queue()

# 创建处理器
processor = BatchProcessor(config, progress_queue)

# 异步处理
thread = processor.process_files_async(file_items)

# 在 GUI 中轮询进度队列
def poll_progress():
    try:
        msg = progress_queue.get_nowait()
        update_ui(msg)
    except queue.Empty:
        pass
    root.after(100, poll_progress)
```

---

## FileListModel API

### 类定义

```python
class FileListModel:
    """文件列表数据模型

    职责:
    - 管理文件列表
    - 处理重复检测
    - 维护文件状态
    """

    def __init__(self) -> None:
        """初始化空列表"""

    @property
    def count(self) -> int:
        """获取文件数量

        Returns:
            int: 文件数量
        """

    def add_files(self, paths: List[Path]) -> Tuple[int, int]:
        """添加文件列表

        Args:
            paths: 文件路径列表

        Returns:
            Tuple[int, int]: (添加数量, 跳过数量)

        注意:
        - 自动去重（基于完整路径）
        - 验证文件存在性
        - 设置默认配色为 DEFAULT
        """

    def remove_files(self, indices: List[int]) -> None:
        """移除指定索引的文件

        Args:
            indices: 要移除的索引列表

        注意:
        - 索引从 0 开始
        - 会自动调整后续索引
        """

    def clear(self) -> None:
        """清空列表"""

    def get_all(self) -> List[FileItem]:
        """获取所有文件

        Returns:
            List[FileItem]: 文件列表副本
        """

    def get_file_by_index(self, index: int) -> FileItem:
        """获取指定索引的文件

        Args:
            index: 文件索引

        Returns:
            FileItem: 文件项

        Raises:
            IndexError: 如果索引无效
        """

    def update_state(self, index: int, state: ProcessState,
                     error: Optional[str] = None,
                     output_path: Optional[Path] = None) -> None:
        """更新文件状态

        Args:
            index: 文件索引
            state: 新状态
            error: 错误信息（如果失败）
            output_path: 输出路径（如果成功）
        """

    def set_color_scheme(self, index: int, color: ColorScheme) -> None:
        """设置文件的配色方案

        Args:
            index: 文件索引
            color: 配色方案
        """

    def get_color_scheme(self, index: int) -> ColorScheme:
        """获取文件的配色方案

        Args:
            index: 文件索引

        Returns:
            ColorScheme: 配色方案
        """

    def is_duplicate(self, path: Path) -> bool:
        """检查文件是否重复

        Args:
            path: 文件路径

        Returns:
            bool: True 如果重复
        """

    def get_pending_count(self) -> int:
        """获取待处理文件数量

        Returns:
            int: 状态为 PENDING 的文件数
        """
```

---

## BatchDialog API

### 类定义

```python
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

    def show(self) -> None:
        """显示对话框（模态）"""

    def get_selected_files(self) -> List[FileItem]:
        """获取用户选择的文件列表

        Returns:
            List[FileItem]: 文件列表
        """

    def get_batch_config(self) -> BatchConfig:
        """获取批量处理配置

        Returns:
            BatchConfig: 用户配置的批量参数
        """
```

### 事件回调

```python
class BatchDialog:
    # ... (上文)

    def _on_add_files_click(self) -> None:
        """处理"添加文件"按钮点击"""

    def _on_remove_files_click(self) -> None:
        """处理"移除选中"按钮点击"""

    def _on_clear_click(self) -> None:
        """处理"清空列表"按钮点击"""

    def _on_color_mode_change(self, mode: ColorMode) -> None:
        """处理配色模式切换

        Args:
            mode: 新的配色模式
        """

    def _on_start_click(self) -> None:
        """处理"开始处理"按钮点击"""

    def _on_cancel_click(self) -> None:
        """处理"取消"按钮点击"""

    def _on_open_dir_click(self) -> None:
        """处理"打开输出目录"按钮点击"""

    def _on_retry_click(self, index: int) -> None:
        """处理单个文件的重试

        Args:
            index: 文件索引
        """

    def _on_retry_all_click(self) -> None:
        """处理"重试所有失败"按钮点击"""

    def _poll_progress(self) -> None:
        """轮询进度更新（在主线程调用）"""
```

---

## BatchLogger API

### 类定义

```python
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

    def create_log_file(self) -> Path:
        """创建新的日志文件

        Returns:
            Path: 日志文件路径

        注意:
        - 文件名包含时间戳
        - 自动创建目录
        """

    def write_header(self, config: BatchConfig, file_count: int,
                     start_time: datetime) -> None:
        """写入日志头部

        Args:
            config: 批量配置
            file_count: 文件数量
            start_time: 开始时间
        """

    def write_file_start(self, index: int, total: int,
                        file_item: FileItem) -> None:
        """写入文件开始处理

        Args:
            index: 当前索引（从1开始）
            total: 总文件数
            file_item: 文件项
        """

    def write_file_success(self, index: int, file_item: FileItem,
                          duration: float) -> None:
        """写入文件处理成功

        Args:
            index: 文件索引
            file_item: 文件项
            duration: 处理耗时
        """

    def write_file_failure(self, index: int, file_item: FileItem,
                          error: str) -> None:
        """写入文件处理失败

        Args:
            index: 文件索引
            file_item: 文件项
            error: 错误信息
        """

    def write_summary(self, summary: BatchSummary) -> None:
        """写入处理摘要

        Args:
            summary: 处理摘要
        """
```

---

## TimeEstimator API

### 类定义

```python
class TimeEstimator:
    """时间估算器

    职责:
    - 记录处理时间
    - 计算平均时间
    - 估算剩余时间
    """

    def __init__(self, total_files: int) -> None:
        """初始化估算器

        Args:
            total_files: 总文件数
        """

    def add_completion(self, duration: float) -> None:
        """记录一个文件的完成时间

        Args:
            duration: 处理耗时（秒）
        """

    def get_eta(self) -> Optional[float]:
        """获取预计剩余时间

        Returns:
            Optional[float]: 剩余秒数，如果数据不足返回 None
        """

    def format_eta(self, eta: float) -> str:
        """格式化剩余时间

        Args:
            eta: 剩余秒数

        Returns:
            str: 格式化的时间字符串
            示例: "~2分30秒", "~45秒"
        """
```

---

## Utility Functions API

### 文件名处理

```python
def generate_output_name(input_path: Path,
                        base_dir: Optional[Path] = None) -> str:
    """生成输出文件名

    Args:
        input_path: 输入文件路径
        base_dir: 基础目录（用于计算相对路径）

    Returns:
        str: 输出文件名（不含路径）

    规则:
    - 获取相对于 base_dir 的路径
    - 替换路径分隔符为 '-'
    - 移除特殊字符
    - 添加 _wordcloud.png 后缀
    """

def resolve_conflict(output_dir: Path, filename: str) -> Path:
    """解决文件名冲突

    Args:
        output_dir: 输出目录
        filename: 文件名

    Returns:
        Path: 不冲突的完整路径

    规则:
    - 如果文件不存在，直接返回
    - 如果存在，添加序号后缀 (_1, _2, ...)
    """

def sanitize_filename(filename: str) -> str:
    """清理文件名中的特殊字符

    Args:
        filename: 原始文件名

    Returns:
        str: 清理后的文件名
    """
```

### 文件验证

```python
def validate_text_file(path: Path) -> Tuple[bool, Optional[str]]:
    """验证是否为有效的文本文件

    Args:
        path: 文件路径

    Returns:
        Tuple[bool, Optional[str]]: (是否有效, 错误信息)
    """

def read_text_file_safe(path: Path) -> Tuple[bool, str, Optional[str]]:
    """安全读取文本文件

    Args:
        path: 文件路径

    Returns:
        Tuple[bool, str, Optional[str]]: (成功, 内容, 错误信息)
    """
```

### 路径工具

```python
def is_writable(path: Path) -> bool:
    """检查目录是否可写

    Args:
        path: 目录路径

    Returns:
        bool: True 如果可写
    """

def ensure_directory(path: Path) -> bool:
    """确保目录存在

    Args:
        path: 目录路径

    Returns:
        bool: True 如果成功或已存在
    """
```

---

## Constants

### 默认值

```python
# 输出目录
DEFAULT_OUTPUT_DIR = Path("outputs/batch")

# 配色方案
DEFAULT_COLOR_SCHEME = ColorScheme.DEFAULT

# 进度更新间隔（毫秒）
PROGRESS_UPDATE_INTERVAL = 100

# 大文件阈值（MB）
LARGE_FILE_THRESHOLD = 10

# 超大文件阈值（MB）
XLARGE_FILE_THRESHOLD = 100
```

### 文件大小限制

```python
# 最大文件大小（字节）
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500MB

# 显示警告的文件大小（字节）
WARN_FILE_SIZE = 10 * 1024 * 1024  # 10MB
```

---

## Error Codes

### 文件错误

```python
class FileError(Enum):
    """文件错误类型"""
    NOT_FOUND = "file_not_found"
    EMPTY = "file_empty"
    TOO_LARGE = "file_too_large"
    NOT_TEXT = "file_not_text"
    READ_ERROR = "file_read_error"
    ENCODING_ERROR = "encoding_error"
```

### 处理错误

```python
class ProcessingError(Enum):
    """处理错误类型"""
    NO_WORDS = "no_words_found"
    VISUALIZATION_ERROR = "visualization_error"
    SAVE_ERROR = "save_error"
    UNKNOWN = "unknown_error"
```

---

*Document Version: 1.0*
*Last Updated: 2026-01-16*
