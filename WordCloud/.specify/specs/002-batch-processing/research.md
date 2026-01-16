# Technical Research Notes

## Overview

本文档记录批量处理功能的技术研究细节和决策依据。

---

## Research Topics

### 1. 文本编码自动检测

**问题：** 用户选择的文本文件可能使用不同编码（UTF-8、GBK、GB2312 等），如何正确读取？

**研究结论：**

| 方案 | 优点 | 缺误 | 决策 |
|------|------|------|------|
| `chardet` 库 | 检测准确率高 | 需要额外依赖 | ❌ 不采用 |
| 尝试多种编码 | 无额外依赖 | 可能误判 | ✅ **采用** |
| 用户指定编码 | 100% 准确 | 用户体验差 | ❌ 不采用 |

**实现方案：**

```python
def read_text_file_safe(path: Path) -> str:
    """安全读取文本文件，尝试多种编码"""
    encodings = ['utf-8', 'gbk', 'gb2312', 'utf-16']

    for encoding in encodings:
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue

    # 所有编码都失败，使用错误处理
    return path.read_text(encoding='utf-8', errors='replace')
```

---

### 2. Tkinter 线程安全更新

**问题：** Worker Thread 如何安全地更新 GUI？

**研究结论：**

Tkinter 的 GUI 更新必须在主线程执行。直接从后台线程更新会导致崩溃或不可预测的行为。

**解决方案：**

```python
class BatchDialog:
    def __init__(self, parent):
        self.parent = parent
        self.progress_queue = queue.Queue()
        self.poll_progress()

    def poll_progress(self):
        """定期检查进度队列（在主线程执行）"""
        try:
            while True:
                msg = self.progress_queue.get_nowait()
                self.update_ui(msg)
        except queue.Empty:
            pass

        # 100ms 后再次检查
        self.parent.after(100, self.poll_progress)
```

**关键点：**
- 使用 `queue.Queue` 进行线程间通信
- 使用 `root.after()` 在主线程轮询
- 避免直接从 Worker Thread 调用 GUI 方法

---

### 3. 文本文件大小限制

**问题：** 大文件（>100MB）可能导致内存问题，如何处理？

**研究结论：**

| 文件大小 | 处理策略 |
|----------|----------|
| < 10MB | 直接读取到内存 |
| 10MB - 100MB | 正常处理，显示警告 |
| \> 100MB | 流式处理或警告用户 |

**实现方案：**

```python
def validate_file_size(path: Path, max_size_mb: int = 100) -> bool:
    """验证文件大小"""
    size_mb = path.stat().st_size / (1024 * 1024)
    if size_mb > max_size_mb:
        # 询问用户是否继续
        return messagebox.askyesno(
            "大文件警告",
            f"文件 {path.name} 较大 ({size_mb:.1f}MB)，处理可能需要较长时间。是否继续？"
        )
    return True
```

---

### 4. 取消操作的实现

**问题：** 如何优雅地取消正在进行的批量处理？

**研究结论：**

使用 `threading.Event` 作为取消标志：

```python
class BatchProcessor:
    def __init__(self):
        self._cancel_event = threading.Event()

    def cancel(self):
        """请求取消"""
        self._cancel_event.set()

    def process_files(self, file_items: List[FileItem]):
        for item in file_items:
            if self._cancel_event.is_set():
                # 清理已生成的文件
                self.cleanup_partial_results()
                break

            self.process_single_file(item)
```

**注意事项：**
- 取消操作不是立即的，等待当前文件处理完成
- 取消后需要清理已生成的图片（原子性原则）
- 使用 `threading.Event` 而非直接终止线程（不安全）

---

### 5. 文件名特殊字符处理

**问题：** 不同操作系统的文件名限制不同，如何确保输出文件名有效？

**研究结论：**

Windows 禁止的字符：`< > : " / \ | ? *`

**实现方案：**

```python
import re

def sanitize_filename(filename: str) -> str:
    """清理文件名中的特殊字符"""
    # 替换路径分隔符
    filename = filename.replace('/', '-').replace('\\', '-')

    # 移除 Windows 禁止的字符
    filename = re.sub(r'[<>:"|?*]', '', filename)

    # 移除控制字符
    filename = re.sub(r'[\x00-\x1f\x7f]', '', filename)

    # 限制长度（Windows MAX_PATH = 260）
    name, ext = os.path.splitext(filename)
    if len(filename) > 250:
        filename = name[:250 - len(ext)] + ext

    return filename
```

---

### 6. 进度条更新频率

**问题：** 过于频繁的进度更新会影响性能

**研究结论：**

| 更新频率 | 用户体验 | CPU 使用 |
|----------|----------|----------|
| 10ms | 非常流畅 | 高 |
| 100ms | 流畅 | 低 |
| 500ms | 卡顿 | 很低 |

**决策：** 使用 100ms 更新间隔

```python
class ProgressTracker:
    def __init__(self):
        self._last_update = 0
        self._update_interval = 0.1  # 100ms

    def should_update(self) -> bool:
        """检查是否应该更新"""
        now = time.time()
        if now - self._last_update >= self._update_interval:
            self._last_update = now
            return True
        return False
```

---

### 7. 内存管理

**问题：** 处理大量文件时如何避免内存泄漏？

**研究结论：**

1. **及时释放资源**
   ```python
   def process_single_file(self, item: FileItem):
       # 处理完成后立即释放
       processor = TextProcessor(config)
       word_freq = processor.process_file(item.path)
       # 生成图片后立即清理
       del processor
       del word_freq
   ```

2. **限制队列大小**
   ```python
   self.progress_queue = queue.Queue(maxsize=10)
   ```

3. **使用弱引用**（可选）
   ```python
   import weakref
   ```

---

### 8. ttk.Treeview 性能

**问题：** 大量文件（100+）时，Treeview 可能变慢

**研究结论：**

| 文件数 | 性能 | 优化措施 |
|--------|------|----------|
| < 50 | 良好 | 无需优化 |
| 50 - 100 | 可接受 | 虚拟滚动 |
| \> 100 | 可能卡顿 | 分页加载 |

**实现方案：**

```python
class FileListView:
    def __init__(self, parent):
        self.tree = ttk.Treeview(parent)
        # 启用虚拟滚动
        self.tree.configure(show='tree headings', selectmode='extended')

    def add_files(self, file_items: List[FileItem]):
        """批量添加文件（优化）"""
        # 暂时禁用重绘
        self.tree.state(['disabled'])

        for item in file_items:
            self.tree.insert('', 'end', values=(...))

        # 恢复重绘
        self.tree.state(['!disabled'])
```

---

### 9. 时间估算算法

**问题：** 如何准确估算剩余时间？

**研究结论：**

| 算法 | 优点 | 缺误 |
|------|------|------|
| 简单平均 | 实现 | 不准确 |
| 移动平均 | 平滑 | 滞后 |
| 指数加权 | 响应快 | 复杂 |

**决策：** 使用简单平均（前5个文件）

```python
class TimeEstimator:
    def __init__(self):
        self.durations = []

    def add_duration(self, duration: float):
        self.durations.append(duration)

    def get_eta(self, remaining: int) -> Optional[float]:
        if len(self.durations) < 3:
            return None  # 数据不足

        # 使用最近5个文件的平均时间
        recent = self.durations[-5:]
        avg = sum(recent) / len(recent)
        return avg * remaining
```

---

### 10. 日志文件大小控制

**问题：** 长期使用可能导致日志文件过大

**研究结论：**

| 策略 | 说明 |
|------|------|
| 单文件追加 | 简单，但会越来越大 |
| 按时间分割 | 每次批量处理一个新文件 |
| 按大小分割 | 复杂 |

**决策：** 每次批量处理生成新的日志文件

```python
def get_log_filename() -> Path:
    """生成带时间戳的日志文件名"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    return Path(f"batch_log_{timestamp}.txt")
```

---

## Library Versions

### 当前项目使用的版本

```txt
# requirements.txt
jieba >= 0.42.1
wordcloud >= 1.9.2
matplotlib >= 3.7.0
numpy >= 1.24.0
```

### 依赖检查

```bash
# 检查已安装的版本
pip list | grep -E "jieba|wordcloud|matplotlib|numpy"
```

**注意：** 批量处理功能不需要额外的依赖，完全基于现有库。

---

## Performance Benchmarks

### 预期性能指标

| 文件大小 | 处理时间 | 内存使用 |
|----------|----------|----------|
| 10KB | ~1秒 | ~50MB |
| 100KB | ~1.5秒 | ~60MB |
| 1MB | ~3秒 | ~100MB |
| 10MB | ~10秒 | ~200MB |
| 100MB | ~60秒 | ~500MB |

### 优化目标

- 单个文件处理时间 < 5 秒（平均）
- UI 响应时间 < 100ms
- 内存使用 < 1GB（100个文件批量处理）

---

## Compatibility

### Python 版本

- **最低要求：** Python 3.11
- **测试版本：** Python 3.11, 3.12
- **dataclass**: 使用 `field()` 需要 Python 3.11+

### 操作系统

- **Windows 10/11**: 主要目标平台
- **macOS**: 应该兼容（Tkinter 跨平台）
- **Linux**: 应该兼容（需要 tkinter 包）

### Tkinter 版本

- Python 3.11+ 自带的 Tkinter 版本足够
- 无需额外安装

---

## Open Questions

### 已解决

1. ✅ 文本编码检测 - 尝试多种编码
2. ✅ 线程安全更新 - queue.Queue + root.after()
3. ✅ 取消操作 - threading.Event
4. ✅ 文件名清理 - 正则表达式

### 待验证

1. ⏳ 大文件（>100MB）的实际内存使用
2. ⏳ 100+ 文件时 Treeview 的性能
3. ⏳ 不同编码文件的实际兼容性

---

## References

### Tkinter Documentation
- [Tkinter](https://docs.python.org/3/library/tkinter.html)
- [ttk.Treeview](https://docs.python.org/3/library/tkinter.ttk.html#tkinter.ttk.Treeview)

### Threading in Python
- [threading](https://docs.python.org/3/library/threading.html)
- [queue](https://docs.python.org/3/library/queue.html)

### File Encoding
- [Unicode HOWTO](https://docs.python.org/3/howto/unicode.html)

### WordCloud Library
- [wordcloud documentation](https://amueller.github.io/word_cloud/)

---

*Document Version: 1.0*
*Last Updated: 2026-01-16*
