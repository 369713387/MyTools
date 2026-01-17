"""进度消息数据模型"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from .message_type import MessageType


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
    def complete() -> 'ProgressMessage':
        """创建完成消息"""
        return ProgressMessage(
            type=MessageType.COMPLETE,
            file_index=-1,
            file_name="",
            progress=100
        )
