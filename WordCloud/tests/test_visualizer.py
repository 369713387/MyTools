"""可视化模块单元测试"""

import pytest
import sys
from pathlib import Path
import os

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.core.visualizer import Visualizer
from src.core.config import VisualizationConfig, VisualizationType, ColorScheme


class TestVisualizer:
    """可视化生成器测试类"""

    @pytest.fixture
    def sample_word_freq(self):
        """示例词频数据"""
        return {
            "人工智能": 15,
            "机器学习": 12,
            "深度学习": 10,
            "神经网络": 8,
            "算法": 7,
            "数据": 6,
            "编程": 5,
            "计算机": 5,
            "分析": 4,
            "技术": 4
        }

    @pytest.fixture
    def config(self):
        """测试配置"""
        return VisualizationConfig(
            width=800,
            height=600,
            dpi=100,
            background_color="white",
            color_scheme=ColorScheme.DEFAULT,
            max_words=50
        )

    def test_initialization(self, config):
        """测试初始化"""
        visualizer = Visualizer(config)
        assert visualizer is not None
        assert visualizer.config == config
        assert visualizer.font_prop is not None

    def test_get_colors_default(self, config):
        """测试获取默认配色"""
        visualizer = Visualizer(config)
        colors = visualizer._get_colors(10)
        assert len(colors) == 10
        assert all(isinstance(c, str) for c in colors)
        assert all(c.startswith("#") for c in colors)

    def test_get_colors_warm(self, sample_word_freq):
        """测试暖色方案"""
        config = VisualizationConfig(color_scheme=ColorScheme.WARM)
        visualizer = Visualizer(config)
        colors = visualizer._get_colors(5)
        assert len(colors) == 5

    def test_get_colors_custom_empty(self, sample_word_freq):
        """测试自定义配色为空时使用默认"""
        config = VisualizationConfig(color_scheme=ColorScheme.CUSTOM, custom_colors=[])
        visualizer = Visualizer(config)
        colors = visualizer._get_colors(5)
        assert len(colors) == 5

    def test_generate_wordcloud(self, config, sample_word_freq, tmp_path):
        """测试词云生成"""
        visualizer = Visualizer(config)
        output_path = tmp_path / "wordcloud_test.png"

        visualizer.generate_wordcloud(sample_word_freq, str(output_path))

        assert output_path.exists()
        assert output_path.stat().st_size > 0

    def test_generate_ranking(self, config, sample_word_freq, tmp_path):
        """测试排行榜生成"""
        visualizer = Visualizer(config)
        output_path = tmp_path / "ranking_test.png"

        visualizer.generate_ranking(sample_word_freq, str(output_path))

        assert output_path.exists()
        assert output_path.stat().st_size > 0

    def test_generate_heatmap(self, config, sample_word_freq, tmp_path):
        """测试热力图生成"""
        visualizer = Visualizer(config)
        output_path = tmp_path / "heatmap_test.png"

        visualizer.generate_heatmap(sample_word_freq, str(output_path))

        assert output_path.exists()
        assert output_path.stat().st_size > 0

    def test_generate_empty_word_freq_raises_error(self, config, tmp_path):
        """测试空词频字典抛出错误"""
        visualizer = Visualizer(config)
        output_path = tmp_path / "empty_test.png"

        with pytest.raises(ValueError, match="词条频率字典为空"):
            visualizer.generate_wordcloud({}, str(output_path))

    def test_generate_ranking_empty_raises_error(self, config, tmp_path):
        """测试空词频字典排行榜抛出错误"""
        visualizer = Visualizer(config)
        output_path = tmp_path / "empty_ranking_test.png"

        with pytest.raises(ValueError, match="词条频率字典为空"):
            visualizer.generate_ranking({}, str(output_path))

    def test_generate_heatmap_empty_raises_error(self, config, tmp_path):
        """测试空词频字典热力图抛出错误"""
        visualizer = Visualizer(config)
        output_path = tmp_path / "empty_heatmap_test.png"

        with pytest.raises(ValueError, match="词条频率字典为空"):
            visualizer.generate_heatmap({}, str(output_path))

    def test_generate_unified_interface(self, config, sample_word_freq, tmp_path):
        """测试统一生成接口"""
        visualizer = Visualizer(config)

        # 测试词云
        output_path = tmp_path / "unified_wordcloud.png"
        visualizer.generate(sample_word_freq, VisualizationType.WORD_CLOUD, str(output_path))
        assert output_path.exists()

        # 测试排行榜
        output_path = tmp_path / "unified_ranking.png"
        visualizer.generate(sample_word_freq, VisualizationType.RANKING, str(output_path))
        assert output_path.exists()

        # 测试热力图
        output_path = tmp_path / "unified_heatmap.png"
        visualizer.generate(sample_word_freq, VisualizationType.HEATMAP, str(output_path))
        assert output_path.exists()

    def test_generate_unsupported_type_raises_error(self, config, sample_word_freq, tmp_path):
        """测试不支持的可视化类型"""
        visualizer = Visualizer(config)
        output_path = tmp_path / "unsupported_test.png"

        # 创建一个无效的枚举值
        invalid_type = "invalid_type"

        with pytest.raises(ValueError):
            visualizer.generate(sample_word_freq, invalid_type, str(output_path))

    def test_colormap_mapping(self, config):
        """测试colormap映射"""
        visualizer = Visualizer(config)

        # 测试各种配色方案
        schemes = [ColorScheme.DEFAULT, ColorScheme.WARM, ColorScheme.COOL, ColorScheme.PASTEL]
        for scheme in schemes:
            visualizer.config.color_scheme = scheme
            colormap = visualizer._get_colormap()
            assert isinstance(colormap, str)
            assert len(colormap) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
