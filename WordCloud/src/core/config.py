"""配置模块 - 定义应用配置数据类"""

from dataclasses import dataclass, field, asdict
from pathlib import Path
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
        def convert_enums(obj):
            """递归转换对象中的枚举类型为字符串值"""
            if isinstance(obj, Enum):
                return obj.value
            elif isinstance(obj, dict):
                return {k: convert_enums(v) for k, v in obj.items()}
            elif isinstance(obj, (list, tuple)):
                return type(obj)(convert_enums(item) for item in obj)
            return obj

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(
                convert_enums(asdict(self)),
                f,
                ensure_ascii=False,
                indent=2
            )

    @classmethod
    def from_json(cls, filepath: str) -> 'AppConfig':
        """从JSON文件加载配置"""
        def convert_enum_values(obj: dict, enum_fields: dict) -> dict:
            """将字符串值转换回枚举类型

            Args:
                obj: 包含枚举字符串值的字典
                enum_fields: 字段名到枚举类型的映射，如 {'color_scheme': ColorScheme}
            """
            result = obj.copy()
            for field_name, enum_type in enum_fields.items():
                if field_name in result and result[field_name] is not None:
                    # 处理可能是列表的情况
                    if isinstance(result[field_name], list):
                        continue
                    try:
                        result[field_name] = enum_type(result[field_name])
                    except (ValueError, KeyError):
                        # 如果值无效，使用枚举的默认值
                        result[field_name] = list(enum_type)[0]
            return result

        config_path = Path(filepath)
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # 处理 processing 配置
        proc_data = data.get('processing', {})
        # 将相对路径转换为绝对路径
        if proc_data.get('stopwords_file'):
            stopwords_path = Path(proc_data['stopwords_file'])
            if not stopwords_path.is_absolute():
                # 假设停用词路径相对于项目根目录
                project_root = config_path.resolve().parent.parent.parent
                proc_data['stopwords_file'] = str(project_root / stopwords_path)
        processing = ProcessingConfig(**proc_data)

        # 处理 visualization 配置，转换枚举值
        viz_data = data.get('visualization', {})
        viz_data = convert_enum_values(viz_data, {
            'color_scheme': ColorScheme
        })
        # 将相对字体路径转换为绝对路径
        if viz_data.get('font_path'):
            font_path = Path(viz_data['font_path'])
            if not font_path.is_absolute():
                # 假设字体路径相对于项目根目录（配置文件的父目录的父目录的父目录）
                project_root = config_path.resolve().parent.parent.parent
                viz_data['font_path'] = str(project_root / font_path)
        visualization = VisualizationConfig(**viz_data)

        return cls(
            processing=processing,
            visualization=visualization,
            output_dir=data.get('output_dir', 'outputs'),
            output_format=data.get('output_format', 'png')
        )
