"""文本处理模块 - 负责分词、过滤、统计"""

import jieba
from collections import Counter
from typing import List, Dict, Tuple, Set, Optional, Any, Union
from pathlib import Path
import re

from .config import ProcessingConfig


class TextProcessor:
    """文本处理器：负责分词、过滤、统计"""

    def __init__(self, config: ProcessingConfig):
        """
        初始化文本处理器

        Args:
            config: 文本处理配置
        """
        self.config = config
        self.stopwords: Set[str] = self._load_stopwords()

        # 编译正则表达式用于中文匹配
        self.chinese_pattern = re.compile(r'^[\u4e00-\u9fa5]+$')

    def _load_stopwords(self) -> Set[str]:
        """加载停用词表"""
        stopwords = set(self.config.custom_stopwords)

        # 从文件加载停用词
        if self.config.stopwords_file:
            file_path = Path(self.config.stopwords_file)
            if file_path.exists():
                with open(file_path, 'r', encoding='utf-8') as f:
                    stopwords.update(line.strip() for line in f if line.strip())

        return stopwords

    def is_valid_word(self, word: str) -> bool:
        """
        验证词条是否有效

        Args:
            word: 待验证的词条

        Returns:
            bool: 是否有效
        """
        # 长度检查
        if not (self.config.min_word_length <= len(word) <= self.config.max_word_length):
            return False

        # 停用词检查
        if word in self.stopwords:
            return False

        # 中文检查
        if not self.chinese_pattern.match(word):
            return False

        return True

    def segment_text(self, text: str) -> List[str]:
        """
        对文本进行分词

        Args:
            text: 输入文本

        Returns:
            List[str]: 分词结果列表
        """
        # 使用jieba分词
        words = jieba.lcut(
            text,
            cut_all=self.config.cut_all,
            HMM=self.config.hmm
        )

        # 过滤无效词条
        valid_words = [
            word.strip()
            for word in words
            if self.is_valid_word(word.strip())
        ]

        return valid_words

    def process_file(self, filepath: str) -> Dict[str, int]:
        """
        处理文本文件

        Args:
            filepath: 文本文件路径

        Returns:
            Dict[str, int]: 词条频率字典

        Raises:
            FileNotFoundError: 当文件不存在时
            UnicodeDecodeError: 当文件编码不是UTF-8时
        """
        # 尝试多种编码读取文件
        text = None
        for encoding in ['utf-8', 'gbk', 'gb2312', 'latin-1']:
            try:
                with open(filepath, 'r', encoding=encoding) as f:
                    text = f.read()
                break
            except UnicodeDecodeError:
                continue

        if text is None:
            raise UnicodeDecodeError(f"无法解码文件: {filepath}")

        return self.process_text(text)

    def process_text(self, text: str) -> Dict[str, int]:
        """
        处理文本并返回词条频率

        Args:
            text: 输入文本

        Returns:
            Dict[str, int]: 词条频率字典
        """
        # 分词
        words = self.segment_text(text)

        # 统计频率
        counter = Counter(words)

        # 过滤低频词
        filtered = {
            word: count
            for word, count in counter.items()
            if count >= self.config.min_frequency
        }

        # 按频率降序排序
        return dict(sorted(filtered.items(), key=lambda x: x[1], reverse=True))

    def get_top_words(self, word_freq: Dict[str, int], top_n: int = 20) -> List[Tuple[str, int]]:
        """
        获取高频词TopN

        Args:
            word_freq: 词条频率字典
            top_n: 返回前N个

        Returns:
            List[Tuple[str, int]]: (词条, 频率) 列表
        """
        return list(word_freq.items())[:top_n]

    def get_statistics(self, word_freq: Dict[str, int]) -> Dict[str, Union[int, Tuple[str, int], None]]:
        """
        获取统计信息

        Args:
            word_freq: 词条频率字典

        Returns:
            Dict: 统计信息
        """
        total_words = sum(word_freq.values())
        unique_words = len(word_freq)

        return {
            'total_words': total_words,
            'unique_words': unique_words,
            'avg_frequency': total_words / unique_words if unique_words > 0 else 0,
            'top_word': max(word_freq.items(), key=lambda x: x[1]) if len(word_freq) > 0 else None
        }
