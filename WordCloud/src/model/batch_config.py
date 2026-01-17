"""批量配置数据模型"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from ..core.config import AppConfig, ColorScheme
from .color_mode import ColorMode
from .file_item import FileItem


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
        # 生成输出文件名
        try:
            relative = input_path.relative_to(input_path.anchor)
        except ValueError:
            relative = input_path

        # 替换路径分隔符
        import re
        name = str(relative).replace('/', '-').replace('\\', '-')

        # 移除特殊字符
        name = re.sub(r'[<>:"|?*]', '', name)

        # 添加后缀
        filename = f"{name}_wordcloud.png"

        output_path = self.output_dir / filename

        # 处理冲突
        if output_path.exists():
            base = filename.stem
            ext = filename.suffix
            for i in range(1, 1000):
                new_name = f"{base}_{i}{ext}"
                new_path = self.output_dir / new_name
                if not new_path.exists():
                    return new_path

        return output_path
