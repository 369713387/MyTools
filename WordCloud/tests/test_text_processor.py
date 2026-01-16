"""文本处理器单元测试"""

import pytest
import sys
from pathlib import Path

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.core.text_processor import TextProcessor
from src.core.config import ProcessingConfig


class TestTextProcessor:
    """文本处理器测试类"""

    def test_initialization(self):
        """测试初始化"""
        config = ProcessingConfig()
        processor = TextProcessor(config)
        assert processor is not None
        assert processor.config == config
        assert isinstance(processor.stopwords, set)

    def test_segment_text(self):
        """测试中文分词"""
        config = ProcessingConfig(custom_stopwords=["是", "的", "了"])
        processor = TextProcessor(config)

        text = "这是一个测试文本，用于测试分词功能。"
        words = processor.segment_text(text)

        assert len(words) > 0
        assert "测试" in words
        assert "文本" in words
        assert "分词" in words
        assert "功能" in words

        # 验证停用词被过滤
        assert "是" not in words
        assert "的" not in words

    def test_stopwords_filtering(self):
        """测试停用词过滤"""
        config = ProcessingConfig(custom_stopwords=["的", "了", "是", "在"])
        processor = TextProcessor(config)

        text = "这是一个测试的文本，在测试中的功能"
        words = processor.segment_text(text)

        assert "的" not in words
        assert "了" not in words
        assert "是" not in words
        assert "在" not in words
        assert "测试" in words
        assert "文本" in words

    def test_word_frequency(self):
        """测试词频统计"""
        config = ProcessingConfig(custom_stopwords=["的", "了", "是"])
        processor = TextProcessor(config)

        text = "测试测试测试文本文本"
        freq = processor.process_text(text)

        assert freq["测试"] == 3
        assert freq["文本"] == 2
        assert len(freq) == 2

    def test_get_top_words(self):
        """测试获取Top词"""
        config = ProcessingConfig()
        processor = TextProcessor(config)

        text = "人工智能是计算机科学的一个分支，人工智能研究包括机器学习、深度学习、神经网络等技术。机器学习是人工智能的子领域。"
        freq = processor.process_text(text)
        top_words = processor.get_top_words(freq, 5)

        assert len(top_words) <= 5
        assert len(top_words[0]) == 2  # (word, count) tuple
        assert top_words[0][1] >= top_words[1][1]  # 按频率降序

    def test_get_statistics(self):
        """测试统计信息"""
        config = ProcessingConfig()
        processor = TextProcessor(config)

        text = "测试测试文本"
        freq = processor.process_text(text)
        stats = processor.get_statistics(freq)

        assert "total_words" in stats
        assert "unique_words" in stats
        assert "avg_frequency" in stats
        assert "top_word" in stats

        assert stats["total_words"] == 3
        assert stats["unique_words"] == 2
        assert stats["avg_frequency"] == 1.5
        assert stats["top_word"] == ("测试", 2)

    def test_empty_text(self):
        """测试空文本处理"""
        config = ProcessingConfig()
        processor = TextProcessor(config)

        freq = processor.process_text("")
        assert freq == {}

        stats = processor.get_statistics(freq)
        assert stats["total_words"] == 0
        assert stats["unique_words"] == 0
        assert stats["avg_frequency"] == 0
        assert stats["top_word"] is None

    def test_process_file(self):
        """测试文件处理"""
        config = ProcessingConfig()
        processor = TextProcessor(config)

        # 使用项目中的测试文件
        test_file = Path(__file__).parent.parent / "test_sample.txt"
        if test_file.exists():
            freq = processor.process_file(str(test_file))
            assert len(freq) > 0
            assert "人工智能" in freq or "算法" in freq

    def test_chinese_word_validation(self):
        """测试中文词条验证"""
        config = ProcessingConfig(min_word_length=2, max_word_length=10)
        processor = TextProcessor(config)

        text = "这是一个测试英文English混合的文本"
        words = processor.segment_text(text)

        # 不应该包含英文单词
        assert "English" not in words
        # 应该只包含中文词
        for word in words:
            assert word == "" or all("\u4e00" <= char <= "\u9fa5" for char in word)

    def test_word_length_filtering(self):
        """测试词条长度过滤"""
        config = ProcessingConfig(min_word_length=2, max_word_length=4)
        processor = TextProcessor(config)

        text = "这是一个测试文本用于验证长度过滤功能"
        words = processor.segment_text(text)

        # 所有词条长度应该在2-4之间
        for word in words:
            assert 2 <= len(word) <= 4


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
