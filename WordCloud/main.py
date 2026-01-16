"""HotWordPicCreater - 热词图片生成工具

程序入口文件
"""

import sys
import tkinter as tk
from pathlib import Path

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.gui.main_window import MainWindow


def main() -> None:
    """主函数"""
    root = tk.Tk()
    app = MainWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
