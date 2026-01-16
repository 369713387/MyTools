# 代码改动日志

记录项目的所有代码变更历史。

---

## 2026-01-16 - 项目初始化

### 改动类型
- 新功能
- 文档更新

### 变更文件
- `main.py` - 程序入口文件，启动 GUI 应用
- `src/core/config.py` - 配置管理类，支持配置保存和加载
- `src/core/text_processor.py` - 文本处理核心逻辑，基于 jieba 实现中文分词
- `src/core/visualizer.py` - 可视化生成器，支持词云、排行榜、热力图
- `src/gui/main_window.py` - Tkinter GUI 主界面实现
- `src/utils/file_handler.py` - 文件处理工具类
- `requirements.txt` - 项目依赖列表
- `README.md` - 项目说明文档
- `.gitignore` - Git 忽略文件配置
- `data/stopwords.txt` - 中文停用词表
- `data/configs/default.json` - 默认配置文件
- `font/` - 中文字体文件
- `tests/` - 单元测试和集成测试

### 改动描述
创建 HotWordPicCreater（热词图片生成工具）项目。这是一个基于 Python 的中文文本分析和可视化工具，主要功能包括：

1. 中文分词：使用 jieba 进行智能中文分词
2. 停用词过滤：支持自定义停用词表
3. 多种可视化方式：
   - 词云图
   - 排行榜 (Top N)
   - 热力图
4. 自定义选项：
   - 配色方案 (默认/暖色/冷色/柔和)
   - 图片尺寸和 DPI
   - 自定义字体 (支持中文字体)
   - 背景颜色
5. GUI 界面：友好的图形用户界面
6. 配置管理：支持保存和加载配置
7. 单元测试：包含文本处理器和可视化器的测试用例

### 相关提交
- Commit: 05ec6f6

---

