"""处理结果数据模型"""

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from .file_item import FileItem


@dataclass
class ProcessingResult:
    """单个文件的处理结果"""

    file_item: FileItem          # 原始文件项
    success: bool                 # 是否成功
    error: Optional[str] = None   # 错误信息
    duration: float = 0.0         # 处理耗时（秒）
    output_path: Optional[Path] = None  # 输出路径

    @property
    def status_symbol(self) -> str:
        """状态符号（用于日志）"""
        return "✓" if self.success else "✗"

    def to_log_line(self) -> str:
        """转换为日志行"""
        if self.success:
            return f"  {self.status_symbol} 成功 - 耗时: {self.duration:.1f}秒 - {self.output_path.name if self.output_path else ''}"
        else:
            return f"  {self.status_symbol} 失败 - {self.error or '未知错误'}"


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
