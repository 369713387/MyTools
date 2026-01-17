"""时间估算器"""

from typing import List, Optional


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
        self.total_files = total_files
        self.durations: List[float] = []

    def add_completion(self, duration: float) -> None:
        """记录一个文件的完成时间

        Args:
            duration: 处理耗时（秒）
        """
        self.durations.append(duration)

    def get_eta(self) -> Optional[float]:
        """获取预计剩余时间

        Returns:
            Optional[float]: 剩余秒数，如果数据不足返回 None
        """
        if len(self.durations) < 3:
            return None

        # 使用最近5个文件的平均时间
        recent = self.durations[-5:]
        avg = sum(recent) / len(recent)
        remaining = self.total_files - len(self.durations)
        return avg * remaining

    def format_eta(self, eta: float) -> str:
        """格式化剩余时间

        Args:
            eta: 剩余秒数

        Returns:
            str: 格式化的时间字符串
            示例: "~2分30秒", "~45秒"
        """
        if eta < 60:
            return f"~{int(eta)}秒"
        elif eta < 3600:
            minutes = int(eta // 60)
            seconds = int(eta % 60)
            return f"~{minutes}分{seconds}秒"
        else:
            hours = int(eta // 3600)
            minutes = int((eta % 3600) // 60)
            return f"~{hours}小时{minutes}分钟"
