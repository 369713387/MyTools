# Implementation Plan: Batch WordCloud Processing

## Metadata

| Field | Value |
|-------|-------|
| **Feature** | Batch WordCloud Processing |
| **Status** | Draft |
| **Created** | 2026-01-16 |

---

## Technology Stack

### Frontend (GUI)
- **Framework:** Tkinter（Python 内置，与现有项目一致）
- **组件:** ttk.Treeview（文件列表）、ttk.Progressbar（进度条）、ttk.Label（状态显示）

### Backend (Logic)
- **Runtime:** Python 3.11+
- **并发:** threading.Thread（后台处理，避免界面冻结）
- **通信:** queue.Queue（线程安全的状态更新）

### Dependencies（现有）
- **文本处理:** jieba >= 0.42.1
- **可视化:** wordcloud >= 1.9.2, matplotlib >= 3.7.0
- **数据处理:** numpy >= 1.24.0

### Infrastructure
- **配置管理:** 现有 AppConfig 类（需扩展）
- **文件处理:** pathlib.Path
- **日志记录:** logging 模块

---

## Architecture Overview

### 组件结构

```
src/
├── gui/
│   ├── main_window.py          # 修改：添加批量处理按钮
│   └── batch_dialog.py         # 新增：批量处理对话框
├── core/
│   ├── config.py               # 修改：扩展 AppConfig 支持批量配置
│   ├── text_processor.py       # 复用：现有文本处理逻辑
│   ├── visualizer.py           # 复用：现有可视化生成
│   └── batch_processor.py      # 新增：批量处理协调器
├── model/
│   ├── file_item.py            # 新增：文件列表项数据模型
│   └── process_state.py        # 新增：处理状态枚举
└── utils/
    ├── file_handler.py         # 复用：文件处理工具
    └── batch_logger.py         # 新增：批量处理日志工具
```

### 类图

```
┌─────────────────────┐
│   MainWindow        │
│─────────────────────│
│ + btn_batch         │
│ + on_batch_click()  │
└──────────┬──────────┘
           │ creates
           ▼
┌─────────────────────┐       ┌─────────────────────┐
│   BatchDialog       │───────│   FileListModel     │
│─────────────────────│       │─────────────────────│
│ + file_list_view    │       │ + items: List[]     │
│ + progress_bar      │◄──────│ + add/remove()      │
│ + color_mode        │       │ + get_color_for()   │
│ + start/cancel()    │       └─────────────────────┘
└──────────┬──────────┘
           │ creates
           ▼
┌─────────────────────┐
│  BatchProcessor     │
│─────────────────────│
│ + worker_thread     │───────┐
│ + progress_queue    │       │
│ + process_file()    │       │ uses
│ + cancel()          │       │
└──────────┬──────────┘       ▼
           │         ┌─────────────────────┐
           │         │  TextProcessor      │
           │         │  Visualizer         │
           │         │  AppConfig          │
           │         └─────────────────────┘
           │
           ▼
┌─────────────────────┐
│  BatchLogger        │
│─────────────────────│
│ + write_log()       │
│ + log_file_path     │
└─────────────────────┘
```

### 处理流程

```
用户选择文件
    │
    ▼
┌─────────────────┐
│ FileListModel   │───► 验证文件（去重、有效性）
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ BatchProcessor  │───► 创建工作线程
└────────┬────────┘
         │
         ▼
┌─────────────────────────────┐
│   Worker Thread Loop        │
│  ┌─────────────────────┐   │
│  │ for file in list:   │   │
│  │   1. 读取配置        │   │
│  │   2. 处理文本        │   │
│  │   3. 生成词云        │   │
│  │   4. 保存图片        │   │
│  │   5. 更新进度        │   │
│  └─────────────────────┘   │
└──────────┬──────────────────┘
           │ progress updates
           ▼
┌─────────────────┐
│ BatchDialog UI  │◄─── queue.Queue（线程安全）
└─────────────────┘
```

---

## Data Model

### ProcessState（处理状态枚举）

```python
from enum import Enum

class ProcessState(Enum):
    """文件处理状态"""
    PENDING = "pending"       # 待处理
    PROCESSING = "processing" # 处理中
    SUCCESS = "success"       # 成功
    FAILED = "failed"         # 失败
```

### FileItem（文件列表项）

```python
@dataclass
class FileItem:
    """文件列表项数据模型"""
    path: Path                          # 文件路径
    file_name: str                      # 文件名
    file_size: int                      # 文件大小（字节）
    color_scheme: ColorScheme           # 配色方案
    state: ProcessState                 # 处理状态
    error_message: Optional[str]        # 错误信息（如果失败）
    output_path: Optional[Path]         # 输出路径（如果成功）

    @property
    def display_name(self) -> str:
        """显示名称（含相对路径）"""
        ...

    @property
    def size_mb(self) -> float:
        """文件大小（MB）"""
        ...
```

### BatchConfig（批量配置）

```python
@dataclass
class BatchConfig:
    """批量处理配置"""
    color_mode: ColorMode               # UNIFIED 或 INDIVIDUAL
    unified_color: ColorScheme          # 统一配色（当 color_mode=UNIFIED）
    output_dir: Path                    # 输出目录
    base_config: AppConfig              # 基础配置（来自主窗口）
    log_file: Path                      # 日志文件路径

class ColorMode(Enum):
    """配色模式"""
    UNIFIED = "unified"     # 统一配色
    INDIVIDUAL = "individual"  # 独立配色
```

### ProcessingResult（处理结果）

```python
@dataclass
class ProcessingResult:
    """单个文件的处理结果"""
    file_item: FileItem
    success: bool
    error: Optional[str] = None
    duration: float = 0.0
    output_path: Optional[Path] = None
```

### BatchSummary（批量摘要）

```python
@dataclass
class BatchSummary:
    """批量处理摘要"""
    total_files: int
    success_count: int
    failed_count: int
    total_duration: float
    start_time: datetime
    end_time: datetime
    failed_files: List[ProcessingResult]
```

---

## API Contracts

### BatchProcessor API

```python
class BatchProcessor:
    """批量处理协调器"""

    def __init__(self, config: BatchConfig, progress_queue: Queue):
        """初始化批量处理器

        Args:
            config: 批量配置
            progress_queue: 进度更新队列（用于线程安全通信）
        """
        ...

    def process_files(self, file_items: List[FileItem]) -> BatchSummary:
        """处理文件列表（阻塞调用）

        Args:
            file_items: 待处理的文件列表

        Returns:
            BatchSummary: 处理摘要
        """
        ...

    def process_files_async(self, file_items: List[FileItem]) -> threading.Thread:
        """异步处理文件列表

        Args:
            file_items: 待处理的文件列表

        Returns:
            threading.Thread: 工作线程
        """
        ...

    def cancel(self) -> None:
        """取消处理"""
        ...

    def is_running(self) -> bool:
        """检查是否正在运行"""
        ...
```

### FileListModel API

```python
class FileListModel:
    """文件列表数据模型"""

    def __init__(self):
        self._items: List[FileItem] = []

    def add_files(self, paths: List[Path]) -> Tuple[int, int]:
        """添加文件列表

        Returns:
            (added_count, skipped_count): 添加数量和跳过数量
        """
        ...

    def remove_files(self, indices: List[int]) -> None:
        """移除指定索引的文件"""
        ...

    def clear(self) -> None:
        """清空列表"""
        ...

    def get_file_by_index(self, index: int) -> FileItem:
        """获取指定索引的文件"""
        ...

    def get_all(self) -> List[FileItem]:
        """获取所有文件"""
        ...

    def update_state(self, index: int, state: ProcessState,
                     error: Optional[str] = None,
                     output_path: Optional[Path] = None) -> None:
        """更新文件状态"""
        ...

    def set_color_scheme(self, index: int, color: ColorScheme) -> None:
        """设置文件的配色方案"""
        ...

    def get_color_scheme(self, index: int) -> ColorScheme:
        """获取文件的配色方案"""
        ...

    def is_duplicate(self, path: Path) -> bool:
        """检查是否重复"""
        ...

    def get_pending_count(self) -> int:
        """获取待处理文件数"""
        ...
```

### BatchLogger API

```python
class BatchLogger:
    """批量处理日志工具"""

    def __init__(self, log_dir: Path):
        """初始化日志器"""
        ...

    def create_log_file(self) -> Path:
        """创建新的日志文件"""
        ...

    def write_header(self, file_count: int, start_time: datetime) -> None:
        """写入日志头部"""
        ...

    def write_file_start(self, file_path: str, index: int) -> None:
        """写入文件开始处理"""
        ...

    def write_file_success(self, file_path: str, duration: float,
                          output_path: Path) -> None:
        """写入文件处理成功"""
        ...

    def write_file_failure(self, file_path: str, error: str) -> None:
        """写入文件处理失败"""
        ...

    def write_summary(self, summary: BatchSummary) -> None:
        """写入处理摘要"""
        ...
```

---

## Implementation Strategy

### Phase 1: 数据模型层
- [ ] 创建 `model/process_state.py` - ProcessState 枚举
- [ ] 创建 `model/file_item.py` - FileItem 数据类
- [ ] 创建 `model/batch_config.py` - BatchConfig、ColorMode
- [ ] 创建 `model/processing_result.py` - ProcessingResult、BatchSummary

### Phase 2: 核心逻辑层
- [ ] 创建 `core/batch_processor.py` - BatchProcessor 核心类
- [ ] 创建 `utils/batch_logger.py` - BatchLogger 工具类
- [ ] 实现线程安全的进度更新机制
- [ ] 实现取消处理逻辑

### Phase 3: GUI 层 - 对话框
- [ ] 创建 `gui/batch_dialog.py` - BatchDialog 主类
- [ ] 实现文件列表视图（ttk.Treeview）
- [ ] 实现配色配置区域（统一/独立切换）
- [ ] 实现进度显示区域
- [ ] 实现控制按钮（开始、取消、打开目录）

### Phase 4: GUI 层 - 主窗口集成
- [ ] 修改 `gui/main_window.py` - 添加批量处理按钮
- [ ] 连接按钮点击事件到打开对话框
- [ ] 传递主窗口配置到批量处理器

### Phase 5: 测试与验证
- [ ] 单元测试 - FileListModel
- [ ] 单元测试 - BatchProcessor
- [ ] 单元测试 - BatchLogger
- [ ] 集成测试 - 完整批量处理流程
- [ ] UI 测试 - 对话框交互
- [ ] 边界情况测试（空文件、大文件、取消等）

---

## Concurrency Model

### 线程架构

```
┌─────────────────────────────────────────────────────────┐
│                    Main Thread (UI)                     │
│  ┌───────────────────────────────────────────────────┐  │
│  │              BatchDialog                          │  │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────────────┐  │  │
│  │  │ File    │  │ Color   │  │  Progress Bar   │  │  │
│  │  │ List    │  │ Config  │  │  (updated via   │  │  │
│  │  │         │  │         │  │   queue polling)│  │  │
│  │  └─────────┘  └─────────┘  └─────────────────┘  │  │
│  └───────────────────────────────────────────────────┘  │
│                          ▲                               │
│                          │ progress_queue               │
└──────────────────────────┼───────────────────────────────┘
                           │
                           │ (thread-safe communication)
                           │
┌──────────────────────────┼───────────────────────────────┐
│                          ▼                               │
│              Worker Thread (Processing)                  │
│  ┌───────────────────────────────────────────────────┐  │
│  │           BatchProcessor.process_files()          │  │
│  │                                                   │  │
│  │  for file_item in file_items:                    │  │
│  │      if cancelled: break                          │  │
│  │      progress_queue.put(START, file_item)         │  │
│  │      try:                                         │  │
│  │          result = process_single_file(file_item)  │  │
│  │          progress_queue.put(SUCCESS, result)      │  │
│  │      except Exception as e:                       │  │
│  │          progress_queue.put(FAILED, error)        │  │
│  └───────────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────────────┘
```

### 进度更新消息格式

```python
@dataclass
class ProgressMessage:
    """进度更新消息"""
    type: MessageType      # START, PROGRESS, SUCCESS, FAILED, COMPLETE
    file_index: int        # 文件索引
    file_name: str         # 文件名
    progress: int          # 进度百分比 (0-100)
    eta: Optional[float]   # 预计剩余时间（秒）
    error: Optional[str]   # 错误信息
```

### 线程安全保证

- 使用 `queue.Queue` 进行线程间通信
- 使用 `threading.Event` 实现取消机制
- GUI 更新通过 `root.after()` 在主线程执行
- 共享状态访问通过 `threading.Lock` 保护

---

## Risk Assessment

| Risk | Impact | Mitigation |
|------|--------|------------|
| **内存泄漏**（大量文件处理） | Medium | 限制同时处理的文件数，及时释放资源 |
| **界面卡顿**（大文件处理） | Medium | 后台线程处理，进度更新节流（100ms 间隔） |
| **文件名冲突**（特殊字符） | Low | 使用严格的文件名清理函数 |
| **线程死锁**（取消机制） | Medium | 使用 timeout 机制，定期检查取消标志 |
| **编码检测失败**（文本文件） | Low | 提供 fallback 编码（utf-8、gbk） |
| **磁盘空间不足** | Medium | 处理前检查可用空间，预估大小 |

---

## Dependencies on Existing Code

### 复用的组件

| 组件 | 用途 | 修改需求 |
|------|------|----------|
| `TextProcessor` | 文本处理和词频统计 | 无修改 |
| `Visualizer` | 词云图片生成 | 无修改 |
| `AppConfig` | 配置管理 | **需扩展**：添加 `BatchConfig` |
| `ColorScheme` | 配色方案枚举 | 无修改 |
| `FileHandler` | 文件读取 | 无修改 |

### 需要修改的现有文件

1. **`src/core/config.py`**
   - 添加 `ColorMode` 枚举
   - 添加 `BatchConfig` 数据类
   - 扩展 `AppConfig` 支持批量配置

2. **`src/gui/main_window.py`**
   - 添加"批量处理"按钮
   - 添加 `on_batch_click()` 方法
   - 传递当前配置给批量对话框

---

## File Naming Logic

### 输出文件名生成算法

```python
def generate_output_name(input_path: Path, base_dir: Path) -> str:
    """生成输出文件名

    规则：
    1. 获取相对于 base_dir 的路径
    2. 替换路径分隔符为 '-'
    3. 移除特殊字符
    4. 添加 _wordcloud.png 后缀

    示例：
    inputs/data.txt → data_wordcloud.png
    inputs/folder1/data.txt → folder1-data_wordcloud.png
    """
    try:
        relative = input_path.relative_to(base_dir)
    except ValueError:
        # 不在 base_dir 下，使用文件名
        relative = input_path.name

    # 替换路径分隔符
    name = str(relative).replace('/', '-').replace('\\', '-')

    # 移除特殊字符
    import re
    name = re.sub(r'[<>:"|?*]', '', name)

    # 添加后缀
    return f"{name}_wordcloud.png"
```

### 冲突处理

```python
def resolve_conflict(output_dir: Path, filename: str) -> Path:
    """解决文件名冲突

    如果文件已存在，添加序号后缀
    """
    output_path = output_dir / filename
    if not output_path.exists():
        return output_path

    # 添加序号
    base = filename.stem
    ext = filename.suffix
    for i in range(1, 1000):
        new_name = f"{base}_{i}{ext}"
        new_path = output_dir / new_name
        if not new_path.exists():
            return new_path

    # 极端情况：返回原路径，让操作系统处理
    return output_path
```

---

## Time Estimation Logic

### 剩余时间计算

```python
class TimeEstimator:
    """时间估算器"""

    def __init__(self, total_files: int):
        self.total_files = total_files
        self.completed_times: List[float] = []

    def add_completion(self, duration: float) -> None:
        """记录一个文件的完成时间"""
        self.completed_times.append(duration)

    def get_eta(self) -> Optional[float]:
        """获取预计剩余时间（秒）"""
        if len(self.completed_times) == 0:
            return None

        # 使用平均时间估算
        avg_time = sum(self.completed_times) / len(self.completed_times)
        remaining = self.total_files - len(self.completed_times)
        return avg_time * remaining

    def format_eta(self, eta: float) -> str:
        """格式化剩余时间"""
        if eta < 60:
            return f"~{int(eta)}秒"
        elif eta < 3600:
            minutes = int(eta // 60)
            seconds = int(eta % 60)
            return f"~{minutes}分{seconds}秒"
        else:
            hours = int(eta // 3600)
            minutes = int((eta % 3600) // 60)
            return f"~{hours}小时{minutes}分钟"
```

---

## Logging Format

### 日志文件示例

```
================================================================================
                      批量词云生成处理日志
================================================================================

开始时间: 2026-01-16 14:30:00
配置信息:
  - 统一配色模式: warm
  - 输出目录: outputs/batch/
  - 待处理文件数: 5

--------------------------------------------------------------------------------

[1/5] 开始处理: samples/sample1.txt
  文件大小: 12.5 KB
  配色方案: warm
  开始时间: 14:30:01
  ✓ 成功 - 耗时: 2.3 秒
  输出: samples-sample1_wordcloud.png

[2/5] 开始处理: samples/sample2.txt
  文件大小: 8.2 KB
  配色方案: warm
  开始时间: 14:30:03
  ✓ 成功 - 耗时: 1.8 秒
  输出: samples-sample2_wordcloud.png

[3/5] 开始处理: samples/empty.txt
  文件大小: 0 KB
  配色方案: warm
  开始时间: 14:30:05
  ✗ 失败 - 文件为空，跳过处理

[4/5] 开始处理: samples/binary.dat
  文件大小: 45.0 KB
  配色方案: warm
  开始时间: 14:30:05
  ✗ 失败 - 无法解码文件内容，不是有效的文本文件

[5/5] 开始处理: samples/data.txt
  文件大小: 15.7 KB
  配色方案: warm
  开始时间: 14:30:05
  ✓ 成功 - 耗时: 2.1 秒
  输出: samples-data_wordcloud.png

--------------------------------------------------------------------------------
处理摘要
--------------------------------------------------------------------------------

结束时间: 2026-01-16 14:30:07
总耗时: 7.2 秒

总计文件: 5
成功: 3 (60%)
失败: 2 (40%)

失败的文件:
  - samples/empty.txt: 文件为空
  - samples/binary.dat: 无法解码文件内容

================================================================================
```

---

## Testing Strategy

### 单元测试

| 测试类 | 覆盖内容 |
|--------|----------|
| `test_file_item.py` | FileItem 数据类、属性计算 |
| `test_file_list_model.py` | 添加、移除、去重、状态更新 |
| `test_batch_processor.py` | 处理逻辑、取消机制、错误处理 |
| `test_batch_logger.py` | 日志写入、格式验证 |
| `test_time_estimator.py` | 时间估算算法 |

### 集成测试

| 测试场景 | 验证内容 |
|----------|----------|
| 正常批量处理 | 多文件成功处理 |
| 单文件失败 | 失败不影响其他文件 |
| 取消操作 | 中途取消正确清理 |
| 文件名冲突 | 正确添加序号 |
| 特殊字符文件名 | 正确清理输出文件名 |
| 大文件处理 | 内存使用合理 |

### UI 测试

| 测试场景 | 验证内容 |
|----------|----------|
| 对话框打开 | 正确显示、配置传递 |
| 文件添加 | 列表更新、去重生效 |
| 配色切换 | 统一/独立模式正确切换 |
| 进度更新 | 实时显示、剩余时间估算 |
| 处理完成 | 摘要显示、日志生成 |

---

## Review Checklist

- [ ] 技术栈与现有项目一致
- [ ] 架构设计支持所有用户故事
- [ ] 数据模型覆盖所有需求
- [ ] API 契约清晰明确
- [ ] 并发模型线程安全
- [ ] 风险评估完整，缓解策略可行
- [ ] 复用现有组件，最小化修改
- [ ] 测试策略覆盖单元、集成、UI

---

*Next Step: Run `/speckit.tasks` to generate actionable task breakdown*
