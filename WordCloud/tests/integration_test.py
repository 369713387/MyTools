"""集成测试 - 生成完整可视化输出"""

import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.text_processor import TextProcessor
from src.core.visualizer import Visualizer
from src.core.config import ProcessingConfig, VisualizationConfig, VisualizationType, ColorScheme


def test_full_pipeline_wordcloud():
    """完整流程测试 - 词云图"""
    print("\n=== 测试词云图生成 ===")

    # 1. 创建文本处理器
    config = ProcessingConfig(
        stopwords_file=str(Path(__file__).parent.parent / "data" / "stopwords.txt")
    )
    processor = TextProcessor(config)

    # 2. 处理测试文件
    test_file = Path(__file__).parent.parent / "test_sample.txt"
    print(f"处理文件: {test_file}")
    word_freq = processor.process_file(str(test_file))
    print(f"找到 {len(word_freq)} 个唯一词条")

    # 显示统计信息
    stats = processor.get_statistics(word_freq)
    print(f"总词数: {stats['total_words']}")
    print(f"平均频率: {stats['avg_frequency']:.2f}")
    print(f"最高频词: {stats['top_word']}")

    # 显示Top 10
    top_words = processor.get_top_words(word_freq, 10)
    print("\nTop 10 热词:")
    for i, (word, freq) in enumerate(top_words, 1):
        print(f"  {i}. {word}: {freq}")

    # 3. 生成词云图
    viz_config = VisualizationConfig(
        width=1200,
        height=800,
        color_scheme=ColorScheme.DEFAULT,
        max_words=100
    )
    visualizer = Visualizer(viz_config)

    output_dir = Path(__file__).parent.parent / "outputs"
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "integration_wordcloud.png"

    visualizer.generate(word_freq, VisualizationType.WORD_CLOUD, str(output_path))
    print(f"\n词云图已保存到: {output_path}")
    print(f"文件大小: {output_path.stat().st_size} 字节")

    assert output_path.exists()
    assert output_path.stat().st_size > 0
    print("[OK] 词云图生成成功")


def test_full_pipeline_ranking():
    """完整流程测试 - 排行榜"""
    print("\n=== 测试排行榜生成 ===")

    # 1. 创建文本处理器
    config = ProcessingConfig()
    processor = TextProcessor(config)

    # 2. 处理测试文件
    test_file = Path(__file__).parent.parent / "test_sample.txt"
    word_freq = processor.process_file(str(test_file))

    # 3. 生成排行榜
    viz_config = VisualizationConfig(
        width=1000,
        height=800,
        color_scheme=ColorScheme.WARM,
        top_n=15
    )
    visualizer = Visualizer(viz_config)

    output_dir = Path(__file__).parent.parent / "outputs"
    output_path = output_dir / "integration_ranking.png"

    visualizer.generate(word_freq, VisualizationType.RANKING, str(output_path))
    print(f"排行榜已保存到: {output_path}")
    print(f"文件大小: {output_path.stat().st_size} 字节")

    assert output_path.exists()
    assert output_path.stat().st_size > 0
    print("[OK] 排行榜生成成功")


def test_full_pipeline_heatmap():
    """完整流程测试 - 热力图"""
    print("\n=== 测试热力图生成 ===")

    # 1. 创建文本处理器
    config = ProcessingConfig()
    processor = TextProcessor(config)

    # 2. 处理测试文件
    test_file = Path(__file__).parent.parent / "test_sample.txt"
    word_freq = processor.process_file(str(test_file))

    # 3. 生成热力图
    viz_config = VisualizationConfig(
        width=800,
        height=1000,
        color_scheme=ColorScheme.COOL,
        top_n=20,
        cmap="YlOrRd"
    )
    visualizer = Visualizer(viz_config)

    output_dir = Path(__file__).parent.parent / "outputs"
    output_path = output_dir / "integration_heatmap.png"

    visualizer.generate(word_freq, VisualizationType.HEATMAP, str(output_path))
    print(f"热力图已保存到: {output_path}")
    print(f"文件大小: {output_path.stat().st_size} 字节")

    assert output_path.exists()
    assert output_path.stat().st_size > 0
    print("[OK] 热力图生成成功")


def test_all_color_schemes():
    """测试所有配色方案"""
    print("\n=== 测试所有配色方案 ===")

    config = ProcessingConfig()
    processor = TextProcessor(config)

    test_file = Path(__file__).parent.parent / "test_sample.txt"
    word_freq = processor.process_file(str(test_file))

    output_dir = Path(__file__).parent.parent / "outputs"
    output_dir.mkdir(exist_ok=True)

    schemes = [
        (ColorScheme.DEFAULT, "default"),
        (ColorScheme.WARM, "warm"),
        (ColorScheme.COOL, "cool"),
        (ColorScheme.PASTEL, "pastel")
    ]

    for scheme, name in schemes:
        viz_config = VisualizationConfig(
            width=800,
            height=600,
            color_scheme=scheme
        )
        visualizer = Visualizer(viz_config)

        output_path = output_dir / f"scheme_{name}_wordcloud.png"
        visualizer.generate(word_freq, VisualizationType.WORD_CLOUD, str(output_path))

        print(f"{name:10s} 配色: {output_path} ({output_path.stat().st_size} 字节)")
        assert output_path.exists()

    print("[OK] 所有配色方案测试完成")


if __name__ == "__main__":
    print("=" * 60)
    print("HotWordPicCreater 集成测试")
    print("=" * 60)

    try:
        test_full_pipeline_wordcloud()
        test_full_pipeline_ranking()
        test_full_pipeline_heatmap()
        test_all_color_schemes()

        print("\n" + "=" * 60)
        print("[OK] 所有集成测试通过！")
        print("=" * 60)
        print(f"\n生成的文件保存在: {Path(__file__).parent.parent / 'outputs'}")

    except Exception as e:
        print(f"\n[ERROR] 测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
