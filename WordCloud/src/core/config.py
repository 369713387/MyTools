"""配置模块 - 定义应用配置数据类"""

from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict
from enum import Enum
import json


class VisualizationType(Enum):
    """可视化类型枚举"""
    WORD_CLOUD = "wordcloud"
    RANKING = "ranking"
    HEATMAP = "heatmap"


class ColorScheme(Enum):
    """配色方案枚举"""
    DEFAULT = "default"
    WARM = "warm"
    COOL = "cool"
    PASTEL = "pastel"
    CUSTOM = "custom"


@dataclass
class VisualizationConfig:
    """可视化配置数据类"""
    # 基础配置
    width: int = 800
    height: int = 600
    dpi: int = 100
    background_color: str = "white"

    # 字体配置
    font_path: Optional[str] = None
    font_size: int = 12

    # 配色方案
    color_scheme: ColorScheme = ColorScheme.DEFAULT
    custom_colors: List[str] = field(default_factory=list)

    # 词云特定配置
    max_words: int = 200
    relative_scaling: float = 0.5
    min_font_size: int = 4

    # 排行榜特定配置
    top_n: int = 20

    # 热力图特定配置
    cmap: str = "YlOrRd"


@dataclass
class ProcessingConfig:
    """文本处理配置"""
    # 停用词配置
    stopwords_file: Optional[str] = None
    custom_stopwords: List[str] = field(default_factory=list)

    # 分词配置
    cut_all: bool = False  # False=精确模式, True=全模式
    hmm: bool = True      # 是否使用HMM模型

    # 过滤配置
    min_word_length: int = 2
    max_word_length: int = 20
    min_frequency: int = 1


@dataclass
class AppConfig:
    """应用总配置"""
    processing: ProcessingConfig = field(default_factory=ProcessingConfig)
    visualization: VisualizationConfig = field(default_factory=VisualizationConfig)

    # 输出配置
    output_dir: str = "outputs"
    output_format: str = "png"

    def to_json(self, filepath: str) -> None:
        """保存配置到JSON文件"""
        def convert_enum(obj):
            if isinstance(obj, Enum):
                return obj.value
            return obj

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(
                {k: convert_enum(v) for k, v in asdict(self).items()},
                f,
                ensure_ascii=False,
                indent=2
            )

    @classmethod
    def from_json(cls, filepath: str) -> 'AppConfig':
        """从JSON文件加载配置"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # 处理枚举值转换
        if 'visualization' in data:
            viz_data = data['visualization']
            if 'color_scheme' in viz_data:
                viz_data['color_scheme'] = ColorScheme(viz_data['color_scheme'])

        # 递归处理嵌套的配置对象
        proc_data = data.get('processing', {})
        processing = ProcessingConfig(**proc_data)

        viz_data = data.get('visualization', {})
        visualization = VisualizationConfig(**viz_data)

        return cls(
            processing=processing,
            visualization=visualization,
            output_dir=data.get('output_dir', 'outputs'),
            output_format=data.get('output_format', 'png')
        )
