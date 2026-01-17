# 代码改动日志

记录项目的所有代码变更历史。

---

## 2026-01-16 - 实现批量处理功能

### 改动类型
- 新功能

### 变更文件
- `src/model/` - 新增数据模型层
  - `process_state.py` - 处理状态枚举
  - `color_mode.py` - 配色模式枚举
  - `message_type.py` - 消息类型枚举
  - `file_item.py` - 文件列表项数据模型
  - `batch_config.py` - 批量配置数据模型
  - `processing_result.py` - 处理结果数据模型
  - `progress_message.py` - 进度消息数据模型
  - `file_list_model.py` - 文件列表管理模型
- `src/core/batch_processor.py` - 批量处理核心类
- `src/utils/batch_file_utils.py` - 文件处理工具函数
- `src/utils/time_estimator.py` - 时间估算器
- `src/utils/batch_logger.py` - 批量处理日志工具
- `src/gui/batch_dialog.py` - 批量处理对话框
- `src/gui/main_window.py` - 添加批量处理按钮

### 改动描述
实现完整的批量处理功能，允许用户一次性选择多个文本文件并生成词云图片。

**核心功能**：
1. **文件列表管理**
   - 多文件选择和添加
   - 自动去重（基于完整路径）
   - 文件移除和清空
   - 实时状态显示

2. **配色配置**
   - 统一配色模式：所有文件使用同一配色
   - 独立配色模式：每个文件单独设置配色
   - 支持 default、warm、cool、pastel 四种配色

3. **批量处理**
   - 后台线程处理，避免界面冻结
   - 实时进度显示（进度条、当前文件、ETA）
   - 支持取消操作（自动清理已生成图片）
   - 单个文件失败不影响其他文件

4. **输出管理**
   - 自动保存到 `outputs/batch/` 目录
   - 智能文件命名（相对路径转 `-`，处理特殊字符）
   - 自动处理文件名冲突（添加序号后缀）
   - 生成处理日志文件

**技术实现**：
- 线程安全通信：使用 `queue.Queue` 进行线程间通信
- 进度更新：使用 `root.after(100, ...)` 在主线程轮询
- 取消机制：使用 `threading.Event` 优雅停止
- 文件编码：尝试多种编码（utf-8、gbk、gb2312、utf-16）
- 错误处理：完整的异常捕获和用户提示

**新增文件（15个）**：
- 8 个数据模型文件
- 3 个工具类文件
- 1 个核心处理器
- 1 个 GUI 对话框
- 2 个主窗口修改

### 相关提交
- Commit: beca24c

---

## 2026-01-16 - 部署 Spec Kit 工具包

### 改动类型
- 新功能
- 配置变更

### 变更文件
- `CLAUDE.md` - 定义 Spec Kit 斜杠命令配置
- `.specify/memory/constitution.md` - 项目宪章和开发原则
- `.specify/scripts/` - 辅助脚本集合
  - `check-prerequisites.sh` - 检查开发环境依赖
  - `common.sh` - 通用函数库
  - `create-new-feature.sh` - 创建新功能分支
  - `setup-plan.sh` - 设置功能计划文件
  - `update-claude-md.sh` - 更新 Claude 配置
- `.specify/templates/` - 开发流程模板
  - `spec-template.md` - 功能规范模板
  - `plan-template.md` - 技术实现计划模板
  - `tasks-template.md` - 任务分解模板

### 改动描述
部署 GitHub Spec Kit 工具包，引入 Spec-Driven Development（规范驱动开发）方法论。

**Spec Kit 核心功能**：
1. **结构化开发流程** - 将 AI 编码助手的使用流程化、标准化
2. **斜杠命令系统**：
   - `/speckit.constitution` - 建立项目治理原则
   - `/speckit.specify` - 定义需求（关注"什么"和"为什么"）
   - `/speckit.plan` - 创建技术实现计划
   - `/speckit.tasks` - 生成可执行的任务列表
   - `/speckit.implement` - 执行实现
   - `/speckit.clarify` - 澄清需求模糊点
   - `/speckit.analyze` - 一致性分析
   - `/speckit.checklist` - 质量检查清单

3. **开发阶段支持**：
   - 0-1 开发（从零生成）
   - 创意探索（并行方案实现）
   - 迭代增强（遗留系统现代化）

**安装方式**：
- 自动初始化命令在 Windows 环境下卡住，采用手动部署方式
- 已创建完整目录结构和模板文件
- 已配置项目宪章，适配 WordCloud 项目特性

### 相关提交
- Commit: 913056a

---

## 2026-01-16 - 修复配置保存和加载功能的bug

### 改动类型
- Bug 修复

### 变更文件
- `src/core/config.py` - 修复配置序列化/反序列化方法

### 改动描述
修复 `AppConfig.to_json()` 和 `AppConfig.from_json()` 方法中的枚举类型处理问题：

1. **to_json 方法问题修复**：
   - 原方法只处理顶层枚举，嵌套 dataclass 对象中的枚举类型未被转换
   - 新增 `convert_enums()` 递归函数，正确处理嵌套字典和列表中的枚举类型
   - 确保所有枚举值在保存到 JSON 时都被转换为字符串值

2. **from_json 方法问题修复**：
   - 重构枚举值转换逻辑，新增 `convert_enum_values()` 辅助函数
   - 改进异常处理，当枚举值无效时使用枚举的第一个默认值而非抛出异常
   - 增加类型安全检查，跳过列表类型的字段避免误处理
   - 正确将字符串值转换回对应的枚举类型

3. **测试验证**：
   - 配置保存后所有字段值正确序列化为 JSON
   - 从 JSON 加载后枚举类型正确恢复（如 ColorScheme.WARM）
   - 默认配置文件可以正确加载

### 相关提交
- Commit: bda540c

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

