"""配色模式枚举"""

from enum import Enum


class ColorMode(Enum):
    """配色模式"""
    UNIFIED = "unified"       # 统一配色
    INDIVIDUAL = "individual" # 独立配色
