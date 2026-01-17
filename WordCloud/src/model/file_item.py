"""文件列表项数据模型"""

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

from ..core.config import ColorScheme
from .process_state import ProcessState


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
    error_message: Optional[str] = None  # 错误信息（如果失败）
    output_path: Optional[Path] = None  # 输出路径（如果成功）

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
