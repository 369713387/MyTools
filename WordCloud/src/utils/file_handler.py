"""文件处理工具模块"""

from pathlib import Path
from typing import Optional


class FileHandler:
    """文件处理工具类"""

    @staticmethod
    def ensure_dir(path: str) -> Path:
        """
        确保目录存在，不存在则创建

        Args:
            path: 目录路径

        Returns:
            Path: 目录路径对象
        """
        p = Path(path)
        p.mkdir(parents=True, exist_ok=True)
        return p

    @staticmethod
    def read_text(filepath: str, encoding: str = 'utf-8') -> str:
        """
        读取文本文件

        Args:
            filepath: 文件路径
            encoding: 文件编码

        Returns:
            str: 文件内容
        """
        with open(filepath, 'r', encoding=encoding) as f:
            return f.read()

    @staticmethod
    def write_text(filepath: str, content: str, encoding: str = 'utf-8') -> None:
        """
        写入文本文件

        Args:
            filepath: 文件路径
            content: 内容
            encoding: 文件编码
        """
        with open(filepath, 'w', encoding=encoding) as f:
            f.write(content)

    @staticmethod
    def validate_file_exists(filepath: str) -> bool:
        """
        验证文件是否存在

        Args:
            filepath: 文件路径

        Returns:
            bool: 是否存在
        """
        return Path(filepath).exists()

    @staticmethod
    def get_file_extension(filepath: str) -> str:
        """
        获取文件扩展名

        Args:
            filepath: 文件路径

        Returns:
            str: 扩展名（带点）
        """
        return Path(filepath).suffix
