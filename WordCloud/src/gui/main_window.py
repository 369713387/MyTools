"""GUI主窗口模块"""

import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from typing import Optional, Dict, List, Tuple, Union

from ..core.config import AppConfig, ProcessingConfig, VisualizationConfig, VisualizationType, ColorScheme
from ..core.text_processor import TextProcessor
from ..core.visualizer import Visualizer
from ..utils.file_handler import FileHandler


class MainWindow:
    """主窗口应用类"""

    def __init__(self, root: tk.Tk):
        """
        初始化主窗口

        Args:
            root: Tkinter根窗口
        """
        self.root = root
        self.root.title("热词图片生成工具 HotWordPicCreater")
        self.root.geometry("1000x700")

        # 配置对象
        self.config = AppConfig()

        # 处理器和可视化器（延迟初始化）
        self.processor: Optional[TextProcessor] = None
        self.visualizer: Optional[Visualizer] = None

        # 当前数据
        self.current_text: Optional[str] = None
        self.current_word_freq: Optional[Dict[str, int]] = None

        # 构建UI
        self._setup_ui()

        # 加载默认配置
        self._load_default_config()

    def _setup_ui(self) -> None:
        """设置用户界面"""
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)

        # 创建各个区域
        self._create_file_section(main_frame)
        self._create_config_section(main_frame)
        self._create_preview_section(main_frame)
        self._create_action_section(main_frame)
        self._create_status_bar(main_frame)

    def _create_file_section(self, parent: ttk.Frame) -> None:
        """创建文件选择区域"""
        file_frame = ttk.LabelFrame(parent, text="文件选择", padding="10")
        file_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))

        # 文件路径输入
        ttk.Label(file_frame, text="文本文件:").grid(row=0, column=0, sticky=tk.W)

        self.file_path_var = tk.StringVar()
        self.file_entry = ttk.Entry(file_frame, textvariable=self.file_path_var, width=60)
        self.file_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(5, 5))

        ttk.Button(file_frame, text="浏览", command=self._browse_file).grid(row=0, column=2)

        # 停用词文件
        ttk.Label(file_frame, text="停用词文件:").grid(row=1, column=0, sticky=tk.W, pady=(5, 0))

        self.stopwords_path_var = tk.StringVar()
        self.stopwords_entry = ttk.Entry(file_frame, textvariable=self.stopwords_path_var, width=60)
        self.stopwords_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(5, 5), pady=(5, 0))

        ttk.Button(file_frame, text="浏览", command=self._browse_stopwords).grid(row=1, column=2, pady=(5, 0))

        file_frame.columnconfigure(1, weight=1)

    def _create_config_section(self, parent: ttk.Frame) -> None:
        """创建配置区域"""
        config_frame = ttk.LabelFrame(parent, text="配置选项", padding="10")
        config_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))

        # 创建Notebook用于分页
        notebook = ttk.Notebook(config_frame)
        notebook.pack(fill=tk.BOTH, expand=True)

        # 基础配置页
        basic_frame = ttk.Frame(notebook, padding="10")
        notebook.add(basic_frame, text="基础")
        self._create_basic_config(basic_frame)

        # 可视化配置页
        vis_frame = ttk.Frame(notebook, padding="10")
        notebook.add(vis_frame, text="可视化")
        self._create_visualization_config(vis_frame)

    def _create_basic_config(self, parent: ttk.Frame) -> None:
        """创建基础配置选项"""
        # 可视化类型
        ttk.Label(parent, text="可视化类型:").grid(row=0, column=0, sticky=tk.W, pady=5)

        self.vis_type_var = tk.StringVar(value=VisualizationType.WORD_CLOUD.value)
        vis_types = [vt.value for vt in VisualizationType]
        self.vis_type_combo = ttk.Combobox(parent, textvariable=self.vis_type_var, values=vis_types, state="readonly")
        self.vis_type_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)

        # 图片尺寸
        ttk.Label(parent, text="宽度:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.width_var = tk.IntVar(value=800)
        ttk.Entry(parent, textvariable=self.width_var, width=10).grid(row=1, column=1, sticky=tk.W, pady=5)

        ttk.Label(parent, text="高度:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.height_var = tk.IntVar(value=600)
        ttk.Entry(parent, textvariable=self.height_var, width=10).grid(row=2, column=1, sticky=tk.W, pady=5)

        # Top N
        ttk.Label(parent, text="Top N:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.top_n_var = tk.IntVar(value=20)
        ttk.Entry(parent, textvariable=self.top_n_var, width=10).grid(row=3, column=1, sticky=tk.W, pady=5)

        # 配色方案
        ttk.Label(parent, text="配色方案:").grid(row=4, column=0, sticky=tk.W, pady=5)

        self.color_scheme_var = tk.StringVar(value=ColorScheme.DEFAULT.value)
        color_schemes = [cs.value for cs in ColorScheme]
        ttk.Combobox(parent, textvariable=self.color_scheme_var, values=color_schemes, state="readonly").grid(
            row=4, column=1, sticky=(tk.W, tk.E), pady=5
        )

        parent.columnconfigure(1, weight=1)

    def _create_visualization_config(self, parent: ttk.Frame) -> None:
        """创建可视化配置选项"""
        # 字体路径
        ttk.Label(parent, text="字体文件:").grid(row=0, column=0, sticky=tk.W, pady=5)

        self.font_path_var = tk.StringVar()
        font_entry = ttk.Entry(parent, textvariable=self.font_path_var, width=30)
        font_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 5))

        ttk.Button(parent, text="浏览", command=self._browse_font).grid(row=0, column=2, pady=5)

        # 背景颜色
        ttk.Label(parent, text="背景颜色:").grid(row=1, column=0, sticky=tk.W, pady=5)

        self.bg_color_var = tk.StringVar(value="white")
        ttk.Entry(parent, textvariable=self.bg_color_var, width=15).grid(row=1, column=1, sticky=tk.W, pady=5)

        # 最大词数
        ttk.Label(parent, text="最大词数:").grid(row=2, column=0, sticky=tk.W, pady=5)

        self.max_words_var = tk.IntVar(value=200)
        ttk.Entry(parent, textvariable=self.max_words_var, width=15).grid(row=2, column=1, sticky=tk.W, pady=5)

        parent.columnconfigure(1, weight=1)

    def _create_preview_section(self, parent: ttk.Frame) -> None:
        """创建预览区域"""
        preview_frame = ttk.LabelFrame(parent, text="预览", padding="10")
        preview_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 创建文本框显示统计信息
        self.stats_text = tk.Text(preview_frame, height=10, width=40)
        self.stats_text.pack(fill=tk.BOTH, expand=True)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(self.stats_text)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.stats_text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.stats_text.yview)

    def _create_action_section(self, parent: ttk.Frame) -> None:
        """创建操作按钮区域"""
        action_frame = ttk.Frame(parent)
        action_frame.grid(row=2, column=0, columnspan=2, pady=10)

        ttk.Button(action_frame, text="处理文本", command=self._process_text, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="生成图片", command=self._generate_image, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="批量处理", command=self._on_batch_click, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="保存配置", command=self._save_config, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="加载配置", command=self._load_config, width=15).pack(side=tk.LEFT, padx=5)

    def _create_status_bar(self, parent: ttk.Frame) -> None:
        """创建状态栏"""
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(parent, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))

    # 事件处理方法
    def _browse_file(self) -> None:
        """浏览并选择文本文件"""
        filepath = filedialog.askopenfilename(
            title="选择文本文件",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")]
        )
        if filepath:
            self.file_path_var.set(filepath)

    def _browse_stopwords(self) -> None:
        """浏览并选择停用词文件"""
        filepath = filedialog.askopenfilename(
            title="选择停用词文件",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")]
        )
        if filepath:
            self.stopwords_path_var.set(filepath)

    def _browse_font(self) -> None:
        """浏览并选择字体文件"""
        filepath = filedialog.askopenfilename(
            title="选择字体文件",
            filetypes=[("字体文件", "*.ttf;*.ttc;*.otf"), ("所有文件", "*.*")]
        )
        if filepath:
            self.font_path_var.set(filepath)

    def _process_text(self) -> None:
        """处理文本"""
        try:
            # 验证输入
            file_path = self.file_path_var.get()
            if not file_path:
                messagebox.showerror("错误", "请选择文本文件")
                return

            if not Path(file_path).exists():
                messagebox.showerror("错误", "文件不存在")
                return

            # 更新配置
            self._update_config_from_ui()

            # 初始化处理器
            self.processor = TextProcessor(self.config.processing)

            # 处理文本
            self.status_var.set("正在处理文本...")
            self.root.update()

            self.current_word_freq = self.processor.process_file(file_path)

            # 获取统计信息
            stats = self.processor.get_statistics(self.current_word_freq)
            top_words = self.processor.get_top_words(self.current_word_freq, 20)

            # 显示统计信息
            self._display_stats(stats, top_words)

            self.status_var.set(f"处理完成！共找到 {len(self.current_word_freq)} 个词条")

        except Exception as e:
            messagebox.showerror("错误", f"处理失败: {str(e)}")
            self.status_var.set("处理失败")

    def _display_stats(self, stats: Dict, top_words: List[Tuple[str, int]]) -> None:
        """显示统计信息"""
        self.stats_text.delete(1.0, tk.END)

        self.stats_text.insert(tk.END, "=== 统计信息 ===\n\n")
        self.stats_text.insert(tk.END, f"总词数: {stats['total_words']}\n")
        self.stats_text.insert(tk.END, f"唯一词条数: {stats['unique_words']}\n")
        self.stats_text.insert(tk.END, f"平均频率: {stats['avg_frequency']:.2f}\n\n")

        if stats['top_word']:
            self.stats_text.insert(tk.END, f"最高频词: {stats['top_word'][0]} ({stats['top_word'][1]}次)\n\n")

        self.stats_text.insert(tk.END, "=== Top 20 热词 ===\n\n")
        for i, (word, freq) in enumerate(top_words, 1):
            self.stats_text.insert(tk.END, f"{i:2d}. {word}: {freq}\n")

    def _generate_image(self) -> None:
        """生成图片"""
        try:
            if not self.current_word_freq:
                messagebox.showerror("错误", "请先处理文本")
                return

            # 更新配置
            self._update_config_from_ui()

            # 初始化可视化器
            self.visualizer = Visualizer(self.config.visualization)

            # 选择保存路径
            vis_type = VisualizationType(self.vis_type_var.get())
            file_types = [
                ("PNG图片", "*.png"),
                ("JPEG图片", "*.jpg"),
                ("PDF文档", "*.pdf"),
                ("所有文件", "*.*")
            ]

            output_path = filedialog.asksaveasfilename(
                title="保存图片",
                defaultextension=".png",
                filetypes=file_types
            )

            if not output_path:
                return

            # 生成图片
            self.status_var.set("正在生成图片...")
            self.root.update()

            self.visualizer.generate(self.current_word_freq, vis_type, output_path)

            self.status_var.set(f"图片已保存到: {output_path}")
            messagebox.showinfo("成功", "图片生成成功！")

        except Exception as e:
            messagebox.showerror("错误", f"生成失败: {str(e)}")
            self.status_var.set("生成失败")

    def _save_config(self) -> None:
        """保存配置"""
        try:
            self._update_config_from_ui()

            filepath = filedialog.asksaveasfilename(
                title="保存配置",
                defaultextension=".json",
                filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
            )

            if filepath:
                self.config.to_json(filepath)
                messagebox.showinfo("成功", "配置已保存！")

        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {str(e)}")

    def _load_config(self) -> None:
        """加载配置"""
        try:
            filepath = filedialog.askopenfilename(
                title="加载配置",
                filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
            )

            if filepath:
                self.config = AppConfig.from_json(filepath)
                self._update_ui_from_config()
                messagebox.showinfo("成功", "配置已加载！")

        except Exception as e:
            messagebox.showerror("错误", f"加载失败: {str(e)}")

    def _update_config_from_ui(self) -> None:
        """从UI更新配置"""
        # 验证数值范围
        width = self.width_var.get()
        height = self.height_var.get()
        top_n = self.top_n_var.get()
        max_words = self.max_words_var.get()

        # 验证范围
        if not (100 <= width <= 4000):
            messagebox.showerror("错误", "宽度必须在100-4000之间")
            self.width_var.set(800)
            return

        if not (100 <= height <= 4000):
            messagebox.showerror("错误", "高度必须在100-4000之间")
            self.height_var.set(600)
            return

        if not (1 <= top_n <= 1000):
            messagebox.showerror("错误", "Top N必须在1-1000之间")
            self.top_n_var.set(20)
            return

        if not (1 <= max_words <= 1000):
            messagebox.showerror("错误", "最大词数必须在1-1000之间")
            self.max_words_var.set(200)
            return

        # 处理配置
        self.config.processing.stopwords_file = self.stopwords_path_var.get() or None

        # 可视化配置
        self.config.visualization.width = width
        self.config.visualization.height = height
        self.config.visualization.top_n = top_n
        self.config.visualization.color_scheme = ColorScheme(self.color_scheme_var.get())
        self.config.visualization.font_path = self.font_path_var.get() or None
        self.config.visualization.background_color = self.bg_color_var.get()
        self.config.visualization.max_words = max_words

    def _update_ui_from_config(self) -> None:
        """从配置更新UI"""
        self.stopwords_path_var.set(self.config.processing.stopwords_file or "")
        self.width_var.set(self.config.visualization.width)
        self.height_var.set(self.config.visualization.height)
        self.top_n_var.set(self.config.visualization.top_n)
        self.color_scheme_var.set(self.config.visualization.color_scheme.value)
        self.font_path_var.set(self.config.visualization.font_path or "")
        self.bg_color_var.set(self.config.visualization.background_color)
        self.max_words_var.set(self.config.visualization.max_words)

    def _load_default_config(self) -> None:
        """加载默认配置"""
        default_config_path = Path(__file__).parent.parent.parent / "data" / "configs" / "default.json"

        if default_config_path.exists():
            try:
                self.config = AppConfig.from_json(str(default_config_path))
                self._update_ui_from_config()
            except (json.JSONDecodeError, FileNotFoundError, KeyError, ValueError):
                # 静默失败，使用默认配置
                pass

    def _on_batch_click(self) -> None:
        """处理批量处理按钮点击"""
        # 更新配置
        self._update_config_from_ui()

        # 导入并打开批量处理对话框
        try:
            from .batch_dialog import BatchDialog
            dialog = BatchDialog(self.root, self.config)
            dialog.show()
        except ImportError as e:
            messagebox.showerror("错误", f"无法打开批量处理功能: {str(e)}")
