"""文件列表数据模型"""

from pathlib import Path
from typing import List, Tuple

from ..core.config import ColorScheme
from .file_item import FileItem
from .process_state import ProcessState


class FileListModel:
    """文件列表数据模型

    职责:
    - 管理文件列表
    - 处理重复检测
    - 维护文件状态
    """

    def __init__(self) -> None:
        """初始化空列表"""
        self._items: List[FileItem] = []

    @property
    def count(self) -> int:
        """获取文件数量

        Returns:
            int: 文件数量
        """
        return len(self._items)

    def add_files(self, paths: List[Path]) -> Tuple[int, int]:
        """添加文件列表

        Args:
            paths: 文件路径列表

        Returns:
            Tuple[int, int]: (添加数量, 跳过数量)

        注意:
        - 自动去重（基于完整路径）
        - 验证文件存在性
        - 设置默认配色为 DEFAULT
        """
        added = 0
        skipped = 0

        for path in paths:
            # 检查重复
            if self.is_duplicate(path):
                skipped += 1
                continue

            # 检查文件存在
            if not path.exists():
                skipped += 1
                continue

            # 创建 FileItem
            item = FileItem(
                path=path,
                file_name=path.name,
                file_size=path.stat().st_size,
                color_scheme=ColorScheme.DEFAULT
            )
            self._items.append(item)
            added += 1

        return added, skipped

    def remove_files(self, indices: List[int]) -> None:
        """移除指定索引的文件

        Args:
            indices: 要移除的索引列表

        注意:
        - 索引从 0 开始
        - 会自动调整后续索引
        """
        # 从大到小排序，避免索引变化问题
        for index in sorted(indices, reverse=True):
            if 0 <= index < len(self._items):
                del self._items[index]

    def clear(self) -> None:
        """清空列表"""
        self._items.clear()

    def get_all(self) -> List[FileItem]:
        """获取所有文件

        Returns:
            List[FileItem]: 文件列表副本
        """
        return list(self._items)

    def get_file_by_index(self, index: int) -> FileItem:
        """获取指定索引的文件

        Args:
            index: 文件索引

        Returns:
            FileItem: 文件项

        Raises:
            IndexError: 如果索引无效
        """
        if not 0 <= index < len(self._items):
            raise IndexError(f"文件索引 {index} 超出范围")
        return self._items[index]

    def update_state(self, index: int, state: ProcessState,
                     error: str = None,
                     output_path: Path = None) -> None:
        """更新文件状态

        Args:
            index: 文件索引
            state: 新状态
            error: 错误信息（如果失败）
            output_path: 输出路径（如果成功）
        """
        if not 0 <= index < len(self._items):
            raise IndexError(f"文件索引 {index} 超出范围")

        self._items[index].state = state
        if error:
            self._items[index].error_message = error
        if output_path:
            self._items[index].output_path = output_path

    def set_color_scheme(self, index: int, color: ColorScheme) -> None:
        """设置文件的配色方案

        Args:
            index: 文件索引
            color: 配色方案
        """
        if not 0 <= index < len(self._items):
            raise IndexError(f"文件索引 {index} 超出范围")
        self._items[index].color_scheme = color

    def get_color_scheme(self, index: int) -> ColorScheme:
        """获取文件的配色方案

        Args:
            index: 文件索引

        Returns:
            ColorScheme: 配色方案
        """
        if not 0 <= index < len(self._items):
            raise IndexError(f"文件索引 {index} 超出范围")
        return self._items[index].color_scheme

    def is_duplicate(self, path: Path) -> bool:
        """检查文件是否重复

        Args:
            path: 文件路径

        Returns:
            bool: True 如果重复
        """
        return any(item.path == path for item in self._items)

    def get_pending_count(self) -> int:
        """获取待处理文件数量

        Returns:
            int: 状态为 PENDING 的文件数
        """
        return sum(1 for item in self._items if item.state == ProcessState.PENDING)
