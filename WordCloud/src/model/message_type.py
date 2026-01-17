"""进度消息类型枚举"""

from enum import Enum


class MessageType(Enum):
    """进度更新消息类型"""
    START = "start"           # 开始处理文件
    PROGRESS = "progress"     # 处理进度更新
    SUCCESS = "success"       # 文件处理成功
    FAILED = "failed"         # 文件处理失败
    COMPLETE = "complete"     # 批量处理完成
