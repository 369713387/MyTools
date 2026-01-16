# Feature Specification: Batch WordCloud Processing

## Metadata

| Field | Value |
|-------|-------|
| **Feature ID** | `002-batch-processing` |
| **Status** | Draft |
| **Created** | 2026-01-16 |
| **Last Updated** | 2026-01-16 |

## Overview

**Objective:** 为 WordCloud 添加批量处理功能，允许用户一次性选择多个文本文件并生成词云图片，提高处理效率。

**User Value:** 用户不再需要逐个选择文件、配置参数、生成图片。批量处理功能让用户可以一次性处理多个文件，节省时间并提高工作效率。

---

## User Stories

### Story 1: 批量选择文件

**As a** 用户
**I want to** 一次性选择多个文本文件
**So that** 我可以批量生成词云图片而不需要重复操作

**Acceptance Criteria:**
- [ ] 提供"批量处理"按钮打开批量处理对话框
- [ ] 支持多文件选择对话框（.txt 文件）
- [ ] 显示已选文件列表（文件名、路径、大小）
- [ ] 支持从列表中移除文件
- [ ] 支持清空文件列表

---

### Story 2: 统一配色方案

**As a** 用户
**I want to** 为所有文件使用统一的配色方案
**So that** 生成的词云图片保持一致的视觉风格

**Acceptance Criteria:**
- [ ] 提供"统一配色"单选选项
- [ ] 统一配色时可选择：default、warm、cool、pastel
- [ ] 选择后应用到所有待处理文件

---

### Story 3: 独立配色方案

**As a** 用户
**I want to** 为每个文件单独设置配色方案
**So that** 不同文件的词云可以有不同的视觉呈现

**Acceptance Criteria:**
- [ ] 提供"独立配色"单选选项
- [ ] 每个文件列表项显示配色下拉选择器
- [ ] 支持为每个文件选择：default、warm、cool、pastel
- [ ] 默认值为 default

---

### Story 4: 进度显示

**As a** 用户
**I want to** 看到批量处理的进度
**So that** 我知道处理状态和剩余时间

**Acceptance Criteria:**
- [ ] 显示整体进度条（x/total）
- [ ] 显示当前处理的文件名
- [ ] 显示当前处理文件的进度
- [ ] 显示已完成的文件数和总文件数
- [ ] 处理完成后显示摘要信息

---

### Story 5: 自动保存

**As a** 用户
**I want to** 生成的图片自动保存到指定目录
**So that** 我不需要为每个文件手动选择保存位置

**Acceptance Criteria:**
- [ ] 图片保存到 `outputs/batch/` 目录
- [ ] 文件名格式：`[原文件名]_wordcloud.png`
- [ ] 如果 `outputs/batch/` 不存在，自动创建
- [ ] 处理完成后在状态栏显示保存路径
- [ ] 支持打开输出目录按钮

---

### Story 6: 错误处理

**As a** 用户
**I want to** 单个文件处理失败不影响其他文件
**So that** 我可以获得尽可能多的输出

**Acceptance Criteria:**
- [ ] 单个文件失败时记录错误但继续处理
- [ ] 在文件列表中标记失败的文件（红色图标）
- [ ] 处理完成后显示失败文件列表和错误原因
- [ ] 支持重试失败的功能

---

## Functional Requirements

### Requirement 1: 批量处理对话框

**Description:** 创建专用的批量处理对话框，包含文件选择、配色配置和执行控制

**Priority:** High

**Features:**
- 文件选择区域（列表视图）
- 配色选项区域（统一/独立切换）
- 进度显示区域
- 控制按钮（开始、取消、打开目录）

**Dependencies:** Requirement 2, Requirement 3

---

### Requirement 2: 文件列表管理

**Description:** 管理待处理的文件列表

**Priority:** High

**Features:**
- 添加文件（支持多选）
- 移除单个文件
- 清空列表
- 显示文件信息（名称、路径、大小、配色方案）
- 标记处理状态（待处理/处理中/成功/失败）

**Dependencies:** None

---

### Requirement 3: 配色方案配置

**Description:** 支持统一配色和独立配色两种模式

**Priority:** Medium

**Features:**
- 统一配色模式：一个配色选择器应用于所有文件
- 独立配色模式：每个文件有自己的配色选择器
- 配色选项：default, warm, cool, pastel
- 切换模式时保留已选择的配色

**Dependencies:** Requirement 2

---

### Requirement 4: 后台处理

**Description:** 在后台线程执行批量处理，避免界面冻结

**Priority:** High

**Features:**
- 使用 Python threading 或 multiprocessing
- 每个文件独立处理
- 支持取消操作
- 线程安全的进度更新

**Dependencies:** Requirement 2, Requirement 3

---

### Requirement 5: 进度反馈

**Description:** 实时显示处理进度和状态

**Priority:** High

**Features:**
- 整体进度条（已完成/总数）
- 当前文件名显示
- 当前文件处理进度
- 已完成/失败文件计数
- 预计剩余时间（可选）

**Dependencies:** Requirement 4

---

### Requirement 6: 文件输出管理

**Description:** 管理生成图片的输出

**Priority:** High

**Features:**
- 创建 `outputs/batch/` 目录
- 生成文件名：`[原文件名]_wordcloud.png`
- 处理文件名冲突（添加序号后缀）
- 记录处理日志（成功/失败）

**Dependencies:** Requirement 4

---

## Non-Functional Requirements

| Category | Requirement |
|----------|-------------|
| **Performance** | 支持同时处理 100+ 个文件 |
| **Performance** | 单个文件处理时间 < 5 秒（平均） |
| **Performance** | UI 响应时间 < 100ms |
| **Usability** | 批量处理操作步骤 <= 3 步 |
| **Reliability** | 单个文件失败不影响其他文件 |
| **Maintainability** | 复用现有的 TextProcessor 和 Visualizer 类 |
| **Accessibility** | 进度信息清晰可见 |

---

## Edge Cases & Constraints

### Known Constraints

1. **内存限制**：大量文件同时处理可能消耗较多内存，需要考虑流式处理
2. **文件路径**：原文件名可能包含特殊字符，需要清理后用作输出文件名
3. **编码问题**：文本文件可能使用不同编码，需要自动检测或提供选项
4. **大文件**：单个大文件（>100MB）处理时间较长，需要特殊处理

### Edge Cases to Handle

1. **空文件**：跳过并记录
2. **非文本文件**：显示错误并跳过
3. **重复文件**：检测并提示用户
4. **输出目录权限**：检查并提示
5. **磁盘空间不足**：检测并提示
6. **用户取消**：优雅地停止当前和后续处理
7. **程序崩溃**：保证已生成的图片不丢失

---

## User Interface Mockups

### 批量处理对话框布局

```
┌─────────────────────────────────────────────────────────┐
│  批量词云生成                              [_] [□] [×]  │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  文件选择                  配色方案                      │
│  ┌─────────────────────┐  ○ 统一配色                    │
│  │ [+ 添加文件]        │  ○ 独立配色                    │
│  │                     │                               │
│  │ ☑ file1.txt (12KB)  │  统一配色: [default ▼]       │
│  │   配色: [warm ▼]    │                               │
│  │ ☑ file2.txt (8KB)   │  或                            │
│  │   配色: [cool ▼]    │  [独立配色选择器嵌入列表中]   │
│  │ ☑ file3.txt (15KB)  │                               │
│  │   配色: [default ▼] │                               │
│  │                     │                               │
│  │ [- 移除选中]        │                               │
│  │ [ 清空列表 ]        │                               │
│  └─────────────────────┘                               │
│                                                          │
│  进度                                                    │
│  ┌─────────────────────────────────────────────────┐   │
│  │ 正在处理: file2.txt                             │   │
│  │ [████████████░░░░░░░░░] 2/5 (40%)               │   │
│  │ 已完成: 2 | 失败: 0 | 剩余: 3                   │   │
│  └─────────────────────────────────────────────────┘   │
│                                                          │
│  [ 开始处理 ]  [ 取消 ]     [ 打开输出目录 ]             │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

---

## Integration with Existing Code

### 复用的现有组件

- `TextProcessor` - 文本处理（词频统计）
- `Visualizer` - 词云生成
- `AppConfig` - 配置管理（需要扩展）
- `ColorScheme` - 配色方案枚举

### 需要新增的组件

- `BatchProcessor` - 批量处理协调器
- `BatchDialog` - 批量处理对话框
- `FileListModel` - 文件列表数据模型
- `ProgressTracker` - 进度跟踪器

---

## Open Questions / Clarifications

*此部分将在 `/speckit.clarify` 阶段填充*

---

## Review & Acceptance Checklist

- [x] 所有用户故事都有清晰的验收标准
- [x] 功能需求详细且无歧义
- [x] 非功能需求已指定
- [x] 边界情况和约束已记录
- [x] 依赖关系已识别
- [x] 用户价值清晰

---

## Next Steps

1. 运行 `/speckit.clarify` 澄清任何模糊点
2. 运行 `/speckit.plan` 创建技术实现计划
3. 运行 `/speckit.tasks` 生成任务列表
4. 运行 `/speckit.implement` 执行实现

---

*Feature ID: 002-batch-processing | Status: Draft*
