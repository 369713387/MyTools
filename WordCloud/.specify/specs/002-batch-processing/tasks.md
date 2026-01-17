# Implementation Tasks: Batch WordCloud Processing

## Overview

**Total Tasks:** 42
**Estimated Duration:** 8-12 小时
**Implementation Phases:** 5

---

## Phase 1: 数据模型层 (Foundation)

### 1.1 创建枚举定义

- [ ] **Task 1.1.1:** 创建 `src/model/__init__.py` 模块初始化文件 `src/model/__init__.py` [P]
- [ ] **Task 1.1.2:** 创建 `ProcessState` 枚举类 `src/model/process_state.py` [P]
- [ ] **Task 1.1.3:** 创建 `ColorMode` 枚举类 `src/model/color_mode.py` [P]
- [ ] **Task 1.1.4:** 创建 `MessageType` 枚举类 `src/model/message_type.py` [P]
- [ ] **Task 1.1.5:** 单元测试 - 枚举类 `tests/test_model_enums.py`

**Checkpoint:** 所有枚举类型定义完成，测试通过

---

### 1.2 创建文件项数据模型

- [ ] **Task 1.2.1:** 创建 `FileItem` 数据类 `src/model/file_item.py`
  - 定义所有字段（path, file_name, file_size, color_scheme, state, etc.）
  - 实现属性方法（display_name, size_mb, size_formatted, etc.）
  - 实现验证方法
- [ ] **Task 1.2.2:** 单元测试 - FileItem `tests/test_file_item.py`

**Checkpoint:** FileItem 数据模型完成并测试通过

---

### 1.3 创建批量配置数据模型

- [ ] **Task 1.3.1:** 创建 `BatchConfig` 数据类 `src/model/batch_config.py`
  - 定义配置字段
  - 实现 `get_color_for_file()` 方法
  - 实现 `get_output_path()` 方法
- [ ] **Task 1.3.2:** 单元测试 - BatchConfig `tests/test_batch_config.py`

**Checkpoint:** BatchConfig 数据模型完成并测试通过

---

### 1.4 创建处理结果数据模型

- [ ] **Task 1.4.1:** 创建 `ProcessingResult` 数据类 `src/model/processing_result.py`
- [ ] **Task 1.4.2:** 创建 `BatchSummary` 数据类 `src/model/batch_summary.py`
- [ ] **Task 1.4.3:** 单元测试 - 结果类 `tests/test_processing_result.py`

**Checkpoint:** 处理结果数据模型完成并测试通过

---

### 1.5 创建进度消息数据模型

- [ ] **Task 1.5.1:** 创建 `ProgressMessage` 数据类 `src/model/progress_message.py`
  - 定义消息字段
  - 实现静态工厂方法（start, progress, success, failed, complete）
- [ ] **Task 1.5.2:** 单元测试 - ProgressMessage `tests/test_progress_message.py`

**Checkpoint:** 进度消息模型完成并测试通过

---

## Phase 2: 核心逻辑层

### 2.1 创建文件列表模型

- [ ] **Task 2.1.1:** 创建 `FileListModel` 类基础结构 `src/model/file_list_model.py`
  - 定义类和初始化方法
  - 实现基础属性（count）
- [ ] **Task 2.1.2:** 实现文件添加方法 `src/model/file_list_model.py`
  - `add_files()` 方法
  - 去重逻辑（基于完整路径）
  - 文件验证（存在性、大小）
  - 返回 (added_count, skipped_count)
- [ ] **Task 2.1.3:** 实现文件移除方法 `src/model/file_list_model.py`
  - `remove_files()` 方法
  - `clear()` 方法
- [ ] **Task 2.1.4:** 实现文件访问方法 `src/model/file_list_model.py`
  - `get_all()`, `get_file_by_index()`
  - `is_duplicate()`, `get_pending_count()`
- [ ] **Task 2.1.5:** 实现状态更新方法 `src/model/file_list_model.py`
  - `update_state()` 方法
  - `set_color_scheme()`, `get_color_scheme()`
- [ ] **Task 2.1.6:** 单元测试 - FileListModel `tests/test_file_list_model.py`

**Checkpoint:** FileListModel 完整实现，测试通过

---

### 2.2 创建工具函数

- [ ] **Task 2.2.1:** 创建文件名处理工具 `src/utils/batch_file_utils.py`
  - `generate_output_name()` - 生成输出文件名
  - `resolve_conflict()` - 解决文件名冲突
  - `sanitize_filename()` - 清理特殊字符
- [ ] **Task 2.2.2:** 创建文件验证工具 `src/utils/batch_file_utils.py`
  - `validate_text_file()` - 验证文本文件
  - `read_text_file_safe()` - 安全读取（多编码尝试）
  - `is_writable()` - 检查目录可写
- [ ] **Task 2.2.3:** 单元测试 - 文件工具 `tests/test_batch_file_utils.py`

**Checkpoint:** 文件处理工具函数完成并测试通过

---

### 2.3 创建时间估算器

- [ ] **Task 2.3.1:** 创建 `TimeEstimator` 类 `src/utils/time_estimator.py`
  - 记录处理时间
  - 计算平均时间
  - 估算剩余时间（基于最近5个文件）
  - 格式化时间显示
- [ ] **Task 2.3.2:** 单元测试 - TimeEstimator `tests/test_time_estimator.py`

**Checkpoint:** 时间估算器完成并测试通过

---

### 2.4 创建批量日志器

- [ ] **Task 2.4.1:** 创建 `BatchLogger` 类基础结构 `src/utils/batch_logger.py`
  - 初始化方法
  - `create_log_file()` - 创建带时间戳的日志文件
- [ ] **Task 2.4.2:** 实现日志写入方法 `src/utils/batch_logger.py`
  - `write_header()` - 写入日志头部
  - `write_file_start()` - 写入文件开始
  - `write_file_success()` - 写入成功
  - `write_file_failure()` - 写入失败
  - `write_summary()` - 写入摘要
- [ ] **Task 2.4.3:** 单元测试 - BatchLogger `tests/test_batch_logger.py`

**Checkpoint:** 批量日志器完成并测试通过

---

### 2.5 创建批量处理器

- [ ] **Task 2.5.1:** 创建 `BatchProcessor` 类基础结构 `src/core/batch_processor.py`
  - 初始化方法（接收 config 和 progress_queue）
  - 定义取消标志（threading.Event）
  - `is_running()` 状态检查
- [ ] **Task 2.5.2:** 实现单个文件处理 `src/core/batch_processor.py`
  - `process_single_file()` 私有方法
  - 使用现有的 TextProcessor 和 Visualizer
  - 错误处理和捕获
  - 生成 ProcessingResult
- [ ] **Task 2.5.3:** 实现同步处理流程 `src/core/batch_processor.py`
  - `process_files()` 方法
  - 循环处理文件列表
  - 检查取消标志
  - 更新进度队列
  - 生成 BatchSummary
- [ ] **Task 2.5.4:** 实现异步处理流程 `src/core/batch_processor.py`
  - `process_files_async()` 方法
  - 创建工作线程
  - 返回线程对象
- [ ] **Task 2.5.5:** 实现取消机制 `src/core/batch_processor.py`
  - `cancel()` 方法
  - `cleanup_partial_results()` 清理已生成图片
- [ ] **Task 2.5.6:** 单元测试 - BatchProcessor `tests/test_batch_processor.py`
  - Mock TextProcessor 和 Visualizer
  - 测试正常流程
  - 测试取消流程
  - 测试错误处理

**Checkpoint:** 批量处理器核心功能完成并测试通过

---

### 2.6 扩展配置类

- [ ] **Task 2.6.1:** 扩展 `AppConfig` 支持批量配置 `src/core/config.py`
  - 添加 BatchConfig 导入
  - 确保与现有配置兼容
- [ ] **Task 2.6.2:** 集成测试 - 配置扩展 `tests/test_config_integration.py`

**Checkpoint:** 配置类扩展完成，向后兼容

---

## Phase 3: GUI 层 - 批量处理对话框

### 3.1 创建对话框基础结构

- [ ] **Task 3.1.1:** 创建 `BatchDialog` 类基础结构 `src/gui/batch_dialog.py`
  - 继承 tkinter.Toplevel 或使用 Frame
  - 初始化方法（接收 parent 和 base_config）
  - 设置对话框标题和大小
- [ ] **Task 3.1.2:** 创建主布局 `src/gui/batch_dialog.py`
  - 顶部区域：文件选择和配色配置
  - 中间区域：文件列表和进度显示
  - 底部区域：控制按钮
- [ ] **Task 3.1.3:** 实现 `show()` 方法 `src/gui/batch_dialog.py`
  - 模态显示
  - 返回配置和文件列表

**Checkpoint:** 对话框基础结构完成

---

### 3.2 实现文件列表视图

- [ ] **Task 3.2.1:** 创建 Treeview 文件列表 `src/gui/batch_dialog.py`
  - 列定义：序号、文件名、大小、配色、状态
  - 滚动条配置
  - 选择模式（扩展选择）
- [ ] **Task 3.2.2:** 实现列表更新方法 `src/gui/batch_dialog.py`
  - `_refresh_file_list()` - 刷新整个列表
  - `_update_file_item()` - 更新单个行
  - 状态图标/颜色映射
- [ [ **Task 3.2.3:** 实现列表操作方法 `src/gui/batch_dialog.py`
  - `_on_add_files_click()` - 打开文件选择对话框
  - `_on_remove_files_click()` - 移除选中项
  - `_on_clear_click()` - 清空列表

**Checkpoint:** 文件列表视图功能完成

---

### 3.3 实现配色配置区域

- [ ] **Task 3.3.1:** 创建配色模式选择 `src/gui/batch_dialog.py`
  - 单选按钮组（统一/独立）
  - `_on_color_mode_change()` 回调
- [ ] **Task 3.3.2:** 实现统一配色 UI `src/gui/batch_dialog.py`
  - 配色下拉选择器
  - 模式切换时显示/隐藏
- [ ] **Task 3.3.3:** 实现独立配色 UI `src/gui/batch_dialog.py`
  - 在文件列表中嵌入配色选择器
  - 单元格编辑支持

**Checkpoint:** 配色配置功能完成

---

### 3.4 实现进度显示区域

- [ ] **Task 3.4.1:** 创建进度条组件 `src/gui/batch_dialog.py`
  - ttk.Progressbar
  - 整体进度显示
  - 文件名显示
  - 统计信息（成功/失败/剩余）
- [ ] **Task 3.4.2:** 实现剩余时间显示 `src/gui/batch_dialog.py`
  - ETA 标签
  - 格式化显示
- [ ] **Task 3.4.3:** 实现进度轮询机制 `src/gui/batch_dialog.py`
  - `_poll_progress()` 方法
  - 使用 root.after(100, ...)
  - 从 queue.Queue 读取消息
  - 更新 UI 元素

**Checkpoint:** 进度显示功能完成

---

### 3.5 实现控制按钮

- [ ] **Task 3.5.1:** 创建按钮布局 `src/gui/batch_dialog.py`
  - [开始处理] 按钮
  - [取消] 按钮
  - [打开输出目录] 按钮
  - [重试失败] 按钮（处理完成后显示）
- [ ] **Task 3.5.2:** 实现按钮状态管理 `src/gui/batch_dialog.py`
  - 处理中禁用开始按钮
  - 取消后恢复按钮状态
  - 完成后显示重试按钮
- [ ] **Task 3.5.3:** 实现按钮回调 `src/gui/batch_dialog.py`
  - `_on_start_click()` - 启动批量处理
  - `_on_cancel_click()` - 取消处理
  - `_on_open_dir_click()` - 打开输出目录
  - `_on_retry_click()` - 重试失败文件

**Checkpoint:** 控制按钮功能完成

---

### 3.6 实现批量处理流程

- [ ] **Task 3.6.1:** 实现 `_on_start_click()` 完整逻辑 `src/gui/batch_dialog.py`
  - 验证文件列表非空
  - 创建 BatchConfig
  - 创建 BatchProcessor
  - 调用 process_files_async()
  - 禁用开始按钮
- [ ] **Task 3.6.2:** 实现进度消息处理 `src/gui/batch_dialog.py`
  - START 消息 - 更新当前文件
  - PROGRESS 消息 - 更新进度条
  - SUCCESS 消息 - 更新列表项状态
  - FAILED 消息 - 标记失败，显示错误
  - COMPLETE 消息 - 显示摘要，启用重试
- [ ] **Task 3.6.3:** 实现取消逻辑 `src/gui/batch_dialog.py`
  - 调用 processor.cancel()
  - 清理已生成的图片
  - 恢复 UI 状态

**Checkpoint:** 批量处理完整流程实现

---

## Phase 4: GUI 层 - 主窗口集成

### 4.1 添加批量处理按钮

- [ ] **Task 4.1.1:** 在主窗口添加批量处理按钮 `src/gui/main_window.py`
  - 在操作按钮区域添加
  - 位置：[处理文本] [生成图片] [批量处理] [保存配置] [加载配置]
- [ ] **Task 4.1.2:** 实现按钮点击事件 `src/gui/main_window.py`
  - `_on_batch_click()` 方法
  - 创建 BatchDialog 实例
  - 传递当前配置

**Checkpoint:** 主窗口批量处理入口完成

---

## Phase 5: 测试与验证

### 5.1 集成测试

- [ ] **Task 5.1.1:** 创建集成测试基础 `tests/integration_test_batch.py`
  - 设置测试环境
  - 创建测试文件
  - 清理测试输出
- [ ] **Task 5.1.2:** 测试完整批量处理流程 `tests/integration_test_batch.py`
  - 多文件成功处理
  - 验证输出文件生成
  - 验证日志文件生成
- [ ] **Task 5.1.3:** 测试错误处理 `tests/integration_test_batch.py`
  - 空文件处理
  - 无效文件处理
  - 验证单个失败不影响其他
- [ ] **Task 5.1.4:** 测试取消操作 `tests/integration_test_batch.py`
  - 处理中取消
  - 验证已生成图片被清理
- [ ] **Task 5.1.5:** 测试文件名冲突 `tests/integration_test_batch.py`
  - 相同文件名不同路径
  - 验证序号后缀正确

**Checkpoint:** 集成测试全部通过

---

### 5.2 UI 测试

- [ ] **Task 5.2.1:** 创建 UI 测试框架 `tests/ui_test_batch_dialog.py`
  - 使用 tkinter 测试工具
  - 模拟用户交互
- [ ] **Task 5.2.2:** 测试对话框交互 `tests/ui_test_batch_dialog.py`
  - 打开对话框
  - 添加文件
  - 切换配色模式
  - 移除文件
- [ ] **Task 5.2.3:** 测试进度更新 `tests/ui_test_batch_dialog.py`
  - 模拟进度消息
  - 验证 UI 更新正确

**Checkpoint:** UI 测试全部通过

---

### 5.3 边界测试

- [ ] **Task 5.3.1:** 大文件测试 `tests/edge_case_test.py`
  - 50MB+ 文件处理
  - 验证内存使用合理
- [ ] **Task 5.3.2:** 大量文件测试 `tests/edge_case_test.py`
  - 100+ 文件批量处理
  - 验证性能可接受
- [ ] **Task 5.3.3:** 特殊字符文件名测试 `tests/edge_case_test.py`
  - 各种特殊字符
  - 验证文件名正确清理

**Checkpoint:** 边界测试全部通过

---

### 5.4 文档和清理

- [ ] **Task 5.4.1:** 更新 README.md `README.md`
  - 添加批量处理功能说明
  - 添加使用示例
- [ ] **Task 5.4.2:** 代码审查和优化
  - 检查代码风格
  - 添加必要的注释
  - 优化性能瓶颈
- [ ] **Task 5.4.3:** 最终验证
  - 运行所有测试
  - 手动测试完整流程
  - 确认无遗留问题

**Checkpoint:** 项目完成，准备发布

---

## Task Conventions

### 执行顺序

1. **串行任务** - 按数字顺序执行
2. **并行任务** - 标记 `[P]` 的任务可同时进行
3. **测试任务** - 在实现任务之后执行

### 文件路径规范

- **模型层**: `src/model/*.py`
- **核心逻辑**: `src/core/*.py`
- **工具函数**: `src/utils/*.py`
- **GUI 组件**: `src/gui/*.py`
- **单元测试**: `tests/test_*.py`
- **集成测试**: `tests/integration_test_*.py`
- **UI 测试**: `tests/ui_test_*.py`

### 依赖关系

```
Phase 1 (数据模型)
    │
    ▼
Phase 2 (核心逻辑)
    │
    ▼
Phase 3 (GUI对话框)
    │
    ▼
Phase 4 (主窗口集成) ──┐
    │                 │
    ▼                 │
Phase 5 (测试) ◄───────┘
```

---

## Execution

运行 `/speckit.implement` 开始执行实现。

---

*Total: 42 tasks across 5 phases*
*Estimated: 8-12 hours of development*
