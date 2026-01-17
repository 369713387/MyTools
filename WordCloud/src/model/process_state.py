"""文件处理状态枚举"""

from enum import Enum


class ProcessState(Enum):
    """文件处理状态"""
    PENDING = "pending"       # 待处理
    PROCESSING = "processing" # 处理中
    SUCCESS = "success"       # 成功
    FAILED = "failed"         # 失败
