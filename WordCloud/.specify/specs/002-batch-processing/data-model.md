# Data Model: Batch WordCloud Processing

## Overview

本文档定义批量处理功能的所有数据模型。

---

## Enumerations

### ProcessState

文件处理状态枚举。

```python
from enum import Enum

class ProcessState(Enum):
    """文件处理状态"""
    PENDING = "pending"       # 待处理
    PROCESSING = "processing" # 处理中
    SUCCESS = "success"       # 成功
    FAILED = "failed"         # 失败
```

**使用场景：**
- `FileItem.state` - 表示单个文件的处理状态
- UI 显示 - 不同状态使用不同图标/颜色

---

### ColorMode

配色模式枚举。

```python
class ColorMode(Enum):
    """配色模式"""
    UNIFIED = "unified"       # 统一配色
    INDIVIDUAL = "individual" # 独立配色
```

**使用场景：**
- `BatchConfig.color_mode` - 控制批量处理的配色模式
- UI 显示 - 单选按钮组

---

### MessageType

进度消息类型枚举。

```python
class MessageType(Enum):
    """进度更新消息类型"""
    START = "start"           # 开始处理文件
    PROGRESS = "progress"     # 处理进度更新
    SUCCESS = "success"       # 文件处理成功
    FAILED = "failed"         # 文件处理失败
    COMPLETE = "complete"     # 批量处理完成
```

**使用场景：**
- `ProgressMessage.type` - 表示进度消息的类型
- 线程间通信 - Worker Thread → Main Thread

---

## Data Classes

### FileItem

文件列表项数据模型。

```python
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from datetime import datetime

@dataclass
class FileItem:
    """文件列表项数据模型"""

    # 基本信息
    path: Path                          # 文件完整路径
    file_name: str                      # 文件名（含扩展名）
    file_size: int                      # 文件大小（字节）

    # 配置
    color_scheme: ColorScheme           # 配色方案

    # 状态
    state: ProcessState = field(default_factory=lambda: ProcessState.PENDING)
    error_message: Optional[str] = None # 错误信息（如果失败）
    output_path: Optional[Path] = None # 输出路径（如果成功）

    # 元数据
    added_at: datetime = field(default_factory=datetime.now)
    processed_at: Optional[datetime] = None
    duration: float = 0.0               # 处理耗时（秒）

    @property
    def display_name(self) -> str:
        """显示名称（含相对路径）"""
        # 如果路径包含父目录，显示相对路径
        if len(self.path.parts) > 1:
            parent = self.path.parent.name
            return f"{parent}/{self.file_name}"
        return self.file_name

    @property
    def size_mb(self) -> float:
        """文件大小（MB）"""
        return self.file_size / (1024 * 1024)

    @property
    def size_formatted(self) -> str:
        """格式化的文件大小"""
        if self.file_size < 1024:
            return f"{self.file_size} B"
        elif self.file_size < 1024 * 1024:
            return f"{self.file_size / 1024:.1f} KB"
        else:
            return f"{self.size_mb:.2f} MB"

    @property
    def is_processing(self) -> bool:
        """是否正在处理"""
        return self.state == ProcessState.PROCESSING

    @property
    def is_completed(self) -> bool:
        """是否已完成（成功或失败）"""
        return self.state in (ProcessState.SUCCESS, ProcessState.FAILED)

    @property
    def status_text(self) -> str:
        """状态文本（用于 UI 显示）"""
        if self.state == ProcessState.PENDING:
            return "待处理"
        elif self.state == ProcessState.PROCESSING:
            return "处理中..."
        elif self.state == ProcessState.SUCCESS:
            return f"成功 ({self.duration:.1f}s)"
        elif self.state == ProcessState.FAILED:
            return f"失败: {self.error_message or '未知错误'}"
        return "未知"
```

**字段说明：**

| 字段 | 类型 | 说明 |
|------|------|------|
| `path` | Path | 文件的完整绝对路径 |
| `file_name` | str | 文件名（如 `data.txt`） |
| `file_size` | int | 文件大小（字节） |
| `color_scheme` | ColorScheme | 该文件的配色方案 |
| `state` | ProcessState | 当前处理状态 |
| `error_message` | str | 错误信息（仅在失败时） |
| `output_path` | Path | 生成的图片路径（仅在成功时） |
| `added_at` | datetime | 添加到列表的时间 |
| `processed_at` | datetime | 处理完成的时间 |
| `duration` | float | 处理耗时（秒） |

---

### BatchConfig

批量处理配置。

```python
@dataclass
class BatchConfig:
    """批量处理配置"""

    # 配色模式
    color_mode: ColorMode = ColorMode.UNIFIED
    unified_color: ColorScheme = ColorScheme.DEFAULT

    # 输出配置
    output_dir: Path = field(default_factory=lambda: Path("outputs/batch"))

    # 基础配置（来自主窗口）
    base_config: AppConfig = field(default_factory=AppConfig)

    # 日志配置
    enable_logging: bool = True
    log_dir: Path = field(default_factory=lambda: Path("outputs/batch"))

    def get_color_for_file(self, file_item: FileItem) -> ColorScheme:
        """获取指定文件的配色方案

        Args:
            file_item: 文件项

        Returns:
            ColorScheme: 配色方案
        """
        if self.color_mode == ColorMode.UNIFIED:
            return self.unified_color
        else:
            return file_item.color_scheme

    def get_output_path(self, input_path: Path) -> Path:
        """获取输出文件路径

        Args:
            input_path: 输入文件路径

        Returns:
            Path: 输出文件路径
        """
        from .utils import generate_output_name, resolve_conflict
        filename = generate_output_name(input_path)
        return resolve_conflict(self.output_dir, filename)
```

**字段说明：**

| 字段 | 类型 | 说明 |
|------|------|------|
| `color_mode` | ColorMode | 配色模式（统一/独立） |
| `unified_color` | ColorScheme | 统一配色方案 |
| `output_dir` | Path | 输出目录 |
| `base_config` | AppConfig | 基础配置（来自主窗口） |
| `enable_logging` | bool | 是否启用日志 |
| `log_dir` | Path | 日志目录 |

---

### ProcessingResult

单个文件的处理结果。

```python
@dataclass
class ProcessingResult:
    """单个文件的处理结果"""

    file_item: FileItem          # 原始文件项
    success: bool                 # 是否成功
    error: Optional[str] = None   # 错误信息
    duration: float = 0.0         # 处理耗时（秒）
    output_path: Optional[Path] = None  # 输出路径

    @property
    def status_emoji(self) -> str:
        """状态图标（用于日志）"""
        return "✓" if self.success else "✗"

    def to_log_line(self) -> str:
        """转换为日志行"""
        if self.success:
            return f"  {self.status_emoji} 成功 - 耗时: {self.duration:.1f}秒 - {self.output_path.name}"
        else:
            return f"  {self.status_emoji} 失败 - {self.error or '未知错误'}"
```

---

### BatchSummary

批量处理摘要。

```python
@dataclass
class BatchSummary:
    """批量处理摘要"""

    total_files: int                    # 总文件数
    success_count: int                  # 成功数
    failed_count: int                   # 失败数
    total_duration: float               # 总耗时（秒）
    start_time: datetime                # 开始时间
    end_time: datetime                  # 结束时间
    results: List[ProcessingResult] = field(default_factory=list)

    @property
    def success_rate(self) -> float:
        """成功率"""
        if self.total_files == 0:
            return 0.0
        return (self.success_count / self.total_files) * 100

    @property
    def avg_duration(self) -> float:
        """平均处理时间（秒）"""
        if self.success_count == 0:
            return 0.0
        return self.total_duration / self.success_count

    @property
    def failed_results(self) -> List[ProcessingResult]:
        """失败的结果列表"""
        return [r for r in self.results if not r.success]

    def to_summary_text(self) -> str:
        """生成摘要文本"""
        lines = [
            "处理摘要",
            "-" * 40,
            f"开始时间: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}",
            f"结束时间: {self.end_time.strftime('%Y-%m-%d %H:%M:%S')}",
            f"总耗时: {self.total_duration:.1f}秒",
            "",
            f"总计文件: {self.total_files}",
            f"成功: {self.success_count} ({self.success_rate:.1f}%)",
            f"失败: {self.failed_count} ({100 - self.success_rate:.1f}%)",
        ]

        if self.failed_results:
            lines.extend([
                "",
                "失败的文件:",
            ])
            for result in self.failed_results:
                lines.append(f"  - {result.file_item.file_name}: {result.error or '未知错误'}")

        return "\n".join(lines)
```

---

### ProgressMessage

进度更新消息。

```python
@dataclass
class ProgressMessage:
    """进度更新消息（线程间通信）"""

    type: MessageType                # 消息类型
    file_index: int                  # 文件索引
    file_name: str                   # 文件名
    progress: int = 0                # 进度百分比 (0-100)
    eta: Optional[float] = None      # 预计剩余时间（秒）
    error: Optional[str] = None      # 错误信息
    output_path: Optional[Path] = None  # 输出路径

    @staticmethod
    def start(file_index: int, file_name: str) -> 'ProgressMessage':
        """创建开始消息"""
        return ProgressMessage(
            type=MessageType.START,
            file_index=file_index,
            file_name=file_name,
            progress=0
        )

    @staticmethod
    def progress(file_index: int, file_name: str, progress: int, eta: float) -> 'ProgressMessage':
        """创建进度更新消息"""
        return ProgressMessage(
            type=MessageType.PROGRESS,
            file_index=file_index,
            file_name=file_name,
            progress=progress,
            eta=eta
        )

    @staticmethod
    def success(file_index: int, file_name: str, output_path: Path, duration: float) -> 'ProgressMessage':
        """创建成功消息"""
        return ProgressMessage(
            type=MessageType.SUCCESS,
            file_index=file_index,
            file_name=file_name,
            progress=100,
            output_path=output_path
        )

    @staticmethod
    def failed(file_index: int, file_name: str, error: str) -> 'ProgressMessage':
        """创建失败消息"""
        return ProgressMessage(
            type=MessageType.FAILED,
            file_index=file_index,
            file_name=file_name,
            error=error
        )

    @staticmethod
    def complete(summary: BatchSummary) -> 'ProgressMessage':
        """创建完成消息（特殊，携带 summary）"""
        return ProgressMessage(
            type=MessageType.COMPLETE,
            file_index=-1,
            file_name="",
            progress=100
        )
```

---

## Relationships

```
┌─────────────────┐
│   BatchConfig   │
│─────────────────│
│ color_mode      │
│ unified_color   │───────┐
│ base_config     │       │
└─────────────────┘       │
                          │ uses
                          ▼
                   ┌─────────────────┐
                   │   FileItem      │
                   │─────────────────│
                   │ path            │
                   │ color_scheme    │
                   │ state           │
                   └─────────────────┘
                          │
                          │ produces
                          ▼
                   ┌─────────────────┐
                   │ProcessingResult │
                   │─────────────────│
                   │ file_item       │
                   │ success         │
                   │ output_path     │
                   └─────────────────┘
                          │
                          │ collected into
                          ▼
                   ┌─────────────────┐
                   │  BatchSummary   │
                   │─────────────────│
                   │ results[]       │
                   │ success_count   │
                   │ total_duration  │
                   └─────────────────┘

┌─────────────────┐       sent via
│ProgressMessage  │═════════════════> Queue
│─────────────────│
│ type            │
│ file_index      │
│ progress        │
│ eta             │
└─────────────────┘
```

---

## Data Validation

### FileItem 验证

```python
def validate_file_item(item: FileItem) -> bool:
    """验证 FileItem 数据有效性

    检查:
    - 文件路径存在
    - 文件大小 > 0
    - 文件是文本文件（通过扩展名或内容检测）
    """
    if not item.path.exists():
        return False
    if item.file_size == 0:
        return False
    # TODO: 添加文本文件检测
    return True
```

### BatchConfig 验证

```python
def validate_batch_config(config: BatchConfig) -> List[str]:
    """验证 BatchConfig，返回错误列表

    检查:
    - 输出目录可写
    - 如果启用日志，日志目录可写
    """
    errors = []

    if not config.output_dir.exists():
        try:
            config.output_dir.mkdir(parents=True)
        except Exception as e:
            errors.append(f"无法创建输出目录: {e}")

    if not is_writable(config.output_dir):
        errors.append(f"输出目录不可写: {config.output_dir}")

    if config.enable_logging:
        if not is_writable(config.log_dir):
            errors.append(f"日志目录不可写: {config.log_dir}")

    return errors
```

---

*Document Version: 1.0*
*Last Updated: 2026-01-16*
