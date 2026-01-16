"""可视化模块 - 负责生成各种类型的图表"""

# 标准库导入
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any

# 第三方库导入
import numpy as np
import matplotlib
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
from wordcloud import WordCloud

# 必须在 pyplot 导入之前调用
matplotlib.use('Agg')

from .config import VisualizationConfig, VisualizationType, ColorScheme


class Visualizer:
    """可视化生成器：负责生成各种类型的图表"""

    # 配色方案定义
    COLOR_SCHEMES = {
        ColorScheme.DEFAULT: ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd'],
        ColorScheme.WARM: ['#d62728', '#ff7f0e', '#ffbb78', '#e377c2', '#ff9896'],
        ColorScheme.COOL: ['#1f77b4', '#17becf', '#aec7e8', '#9edae5', '#98df8a'],
        ColorScheme.PASTEL: ['#fbb4ae', '#b3cde3', '#ccebc5', '#decbe4', '#fed9a6'],
    }

    def __init__(self, config: VisualizationConfig):
        """
        初始化可视化生成器

        Args:
            config: 可视化配置
        """
        self.config = config

        # 设置中文字体
        self._setup_font()

        # 设置matplotlib样式
        plt.rcParams['font.sans-serif'] = [self._get_font_name()]
        plt.rcParams['axes.unicode_minus'] = False

    def _setup_font(self) -> None:
        """设置字体"""
        if self.config.font_path:
            # 自定义字体
            font_prop = fm.FontProperties(fname=self.config.font_path)
            self.font_prop = font_prop
        else:
            # 尝试使用系统字体
            system_fonts = [
                'SimHei',      # 黑体
                'Microsoft YaHei',  # 微软雅黑
                'PingFang SC',  # 苹方
                'STHeiti',     # 华文黑体
            ]
            for font_name in system_fonts:
                try:
                    self.font_prop = fm.FontProperties(family=font_name)
                    break
                except (ValueError, RuntimeError):
                    continue
            else:
                self.font_prop = fm.FontProperties()

    def _get_font_name(self) -> str:
        """获取字体名称"""
        return self.font_prop.get_name() if hasattr(self.font_prop, 'get_name') else 'SimHei'

    def _get_colors(self, n: int) -> List[str]:
        """
        获取颜色列表

        Args:
            n: 需要的颜色数量

        Returns:
            List[str]: 颜色列表
        """
        if self.config.color_scheme == ColorScheme.CUSTOM:
            colors = self.config.custom_colors
            # 如果自定义颜色为空，使用默认方案
            if not colors:
                colors = self.COLOR_SCHEMES[ColorScheme.DEFAULT]
        else:
            colors = self.COLOR_SCHEMES.get(
                self.config.color_scheme,
                self.COLOR_SCHEMES[ColorScheme.DEFAULT]
            )

        # 确保颜色列表不为空
        if not colors:
            colors = self.COLOR_SCHEMES[ColorScheme.DEFAULT]

        # 循环使用颜色
        return (colors * ((n // len(colors)) + 1))[:n]

    def generate_wordcloud(
        self,
        word_freq: Dict[str, int],
        output_path: str
    ) -> None:
        """
        生成词云图

        Args:
            word_freq: 词条频率字典
            output_path: 输出文件路径

        Raises:
            ValueError: 当词条频率字典为空时
        """
        if not word_freq:
            raise ValueError("词条频率字典为空，无法生成词云")

        # 准备字体路径
        font_path = self.config.font_path

        # 创建WordCloud对象
        wc = WordCloud(
            width=self.config.width,
            height=self.config.height,
            background_color=self.config.background_color,
            font_path=font_path,
            max_words=self.config.max_words,
            relative_scaling=self.config.relative_scaling,
            min_font_size=self.config.min_font_size,
            colormap=self._get_colormap(),
        )

        # 生成词云
        wc.generate_from_frequencies(word_freq)

        # 保存图片
        wc.to_file(output_path)

    def generate_ranking(
        self,
        word_freq: Dict[str, int],
        output_path: str
    ) -> None:
        """
        生成排行榜（水平柱状图）

        Args:
            word_freq: 词条频率字典
            output_path: 输出文件路径

        Raises:
            ValueError: 当词条频率字典为空时
        """
        # 获取Top N
        top_words = list(word_freq.items())[:self.config.top_n]
        if not top_words:
            raise ValueError("词条频率字典为空，无法生成排行榜")

        words, frequencies = zip(*top_words)
        words = list(words)[::-1]  # 反转让高频在顶部
        frequencies = list(frequencies)[::-1]

        # 创建图表
        fig, ax = plt.subplots(figsize=(
            self.config.width / 100,
            self.config.height / 100
        ), dpi=self.config.dpi)

        try:
            colors = self._get_colors(len(words))

            bars = ax.barh(range(len(words)), frequencies, color=colors)

            # 设置标签
            ax.set_yticks(range(len(words)))
            ax.set_yticklabels(words, fontproperties=self.font_prop)
            ax.set_xlabel('频率', fontproperties=self.font_prop)
            ax.set_title(f'Top {len(words)} 热词排行榜', fontproperties=self.font_prop)

            # 在柱子上显示数值
            for i, (bar, freq) in enumerate(zip(bars, frequencies)):
                ax.text(
                    bar.get_width() + max(frequencies) * 0.01,
                    bar.get_y() + bar.get_height() / 2,
                    str(freq),
                    va='center',
                    fontsize=self.config.font_size - 2,
                    fontproperties=self.font_prop
                )

            plt.tight_layout()
            plt.savefig(output_path, dpi=self.config.dpi, bbox_inches='tight')
        finally:
            plt.close()

    def generate_heatmap(
        self,
        word_freq: Dict[str, int],
        output_path: str
    ) -> None:
        """
        生成热力图（词频热力矩阵）

        Args:
            word_freq: 词条频率字典
            output_path: 输出文件路径

        Raises:
            ValueError: 当词条频率字典为空时
        """
        # 获取Top N
        top_words = list(word_freq.items())[:self.config.top_n]
        if not top_words:
            raise ValueError("词条频率字典为空，无法生成热力图")

        words, frequencies = zip(*top_words)

        # 创建热力矩阵（这里用频率的一维热力条展示）
        # 将频率归一化到0-1范围
        max_freq = max(frequencies)
        normalized_freqs = [f / max_freq for f in frequencies]

        # 创建数据矩阵（创建一个渐变的热力条）
        data = np.array(normalized_freqs).reshape(-1, 1)

        # 创建图表
        fig, ax = plt.subplots(figsize=(
            self.config.width / 100,
            max(self.config.height / 100, len(words) * 0.5)
        ), dpi=self.config.dpi)

        try:
            # 绘制热力图
            im = ax.imshow(
                data,
                cmap=self.config.cmap,
                aspect='auto',
                interpolation='nearest'
            )

            # 设置刻度
            ax.set_yticks(range(len(words)))
            ax.set_yticklabels(words, fontproperties=self.font_prop)
            ax.set_xticks([])

            # 在热力条上显示频率
            for i, (word, freq) in enumerate(top_words):
                text_color = 'white' if normalized_freqs[i] > 0.5 else 'black'
                ax.text(
                    0,
                    i,
                    str(freq),
                    ha='center',
                    va='center',
                    color=text_color,
                    fontproperties=self.font_prop,
                    fontsize=self.config.font_size
                )

            ax.set_title('热词频率热力图', fontproperties=self.font_prop)

            # 添加颜色条
            cbar = plt.colorbar(im, ax=ax, orientation='horizontal', pad=0.1)
            cbar.set_label('归一化频率', fontproperties=self.font_prop)

            plt.tight_layout()
            plt.savefig(output_path, dpi=self.config.dpi, bbox_inches='tight')
        finally:
            plt.close()

    def _get_colormap(self) -> str:
        """获取colormap名称"""
        colormap_map = {
            ColorScheme.DEFAULT: 'viridis',
            ColorScheme.WARM: 'autumn',
            ColorScheme.COOL: 'cool',
            ColorScheme.PASTEL: 'Pastel1',
        }
        return colormap_map.get(self.config.color_scheme, 'viridis')

    def generate(
        self,
        word_freq: Dict[str, int],
        vis_type: VisualizationType,
        output_path: str
    ) -> None:
        """
        生成指定类型的可视化

        Args:
            word_freq: 词条频率字典
            vis_type: 可视化类型
            output_path: 输出文件路径
        """
        generators = {
            VisualizationType.WORD_CLOUD: self.generate_wordcloud,
            VisualizationType.RANKING: self.generate_ranking,
            VisualizationType.HEATMAP: self.generate_heatmap,
        }

        generator = generators.get(vis_type)
        if generator:
            generator(word_freq, output_path)
        else:
            raise ValueError(f"Unsupported visualization type: {vis_type}")
