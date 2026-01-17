"""批量处理文件工具函数"""

import re
from pathlib import Path
from typing import Tuple, Optional


def generate_output_name(input_path: Path,
                        base_dir: Optional[Path] = None) -> str:
    """生成输出文件名

    Args:
        input_path: 输入文件路径
        base_dir: 基础目录（用于计算相对路径）

    Returns:
        str: 输出文件名（不含路径）

    规则:
    - 获取相对于 base_dir 的路径
    - 替换路径分隔符为 '-'
    - 移除特殊字符
    - 添加 _wordcloud.png 后缀
    """
    try:
        relative = input_path.relative_to(base_dir) if base_dir else input_path
    except ValueError:
        # 不在 base_dir 下，使用文件名
        relative = input_path.name

    # 替换路径分隔符
    name = str(relative).replace('/', '-').replace('\\', '-')

    # 移除特殊字符
    name = re.sub(r'[<>:"|?*]', '', name)

    # 移除控制字符
    name = re.sub(r'[\x00-\x1f\x7f]', '', name)

    # 限制长度
    if len(name) > 250:
        name = name[:250]

    # 添加后缀
    return f"{name}_wordcloud.png"


def resolve_conflict(output_dir: Path, filename: str) -> Path:
    """解决文件名冲突

    Args:
        output_dir: 输出目录
        filename: 文件名

    Returns:
        Path: 不冲突的完整路径
    """
    output_path = output_dir / filename
    if not output_path.exists():
        return output_path

    # 添加序号
    base = Path(filename).stem
    ext = Path(filename).suffix
    for i in range(1, 1000):
        new_name = f"{base}_{i}{ext}"
        new_path = output_dir / new_name
        if not new_path.exists():
            return new_path

    # 极端情况：返回原路径
    return output_path


def sanitize_filename(filename: str) -> str:
    """清理文件名中的特殊字符

    Args:
        filename: 原始文件名

    Returns:
        str: 清理后的文件名
    """
    # 替换路径分隔符
    filename = filename.replace('/', '-').replace('\\', '-')

    # 移除 Windows 禁止的字符
    filename = re.sub(r'[<>:"|?*]', '', filename)

    # 移除控制字符
    filename = re.sub(r'[\x00-\x1f\x7f]', '', filename)

    # 限制长度
    if len(filename) > 250:
        name, ext = Path(filename).stem, Path(filename).suffix
        filename = name[:250 - len(ext)] + ext

    return filename


def validate_text_file(path: Path) -> Tuple[bool, Optional[str]]:
    """验证是否为有效的文本文件

    Args:
        path: 文件路径

    Returns:
        Tuple[bool, Optional[str]]: (是否有效, 错误信息)
    """
    if not path.exists():
        return False, "文件不存在"

    if path.is_dir():
        return False, "是目录而非文件"

    if path.stat().st_size == 0:
        return False, "文件为空"

    # 检查扩展名（可选）
    if path.suffix.lower() not in ['.txt', '.text', '.md', '']:
        return False, "不支持的文件类型"

    return True, None


def read_text_file_safe(path: Path) -> Tuple[bool, str, Optional[str]]:
    """安全读取文本文件

    Args:
        path: 文件路径

    Returns:
        Tuple[bool, str, Optional[str]]: (成功, 内容, 错误信息)
    """
    encodings = ['utf-8', 'gbk', 'gb2312', 'utf-16']

    for encoding in encodings:
        try:
            content = path.read_text(encoding=encoding)
            return True, content, None
        except UnicodeDecodeError:
            continue
        except Exception as e:
            return False, "", f"读取文件失败: {str(e)}"

    # 所有编码都失败，使用错误处理
    try:
        content = path.read_text(encoding='utf-8', errors='replace')
        return True, content, "部分字符编码错误"
    except Exception as e:
        return False, "", f"无法读取文件: {str(e)}"


def is_writable(path: Path) -> bool:
    """检查目录是否可写

    Args:
        path: 目录路径

    Returns:
        bool: True 如果可写
    """
    if not path.exists():
        try:
            path.mkdir(parents=True, exist_ok=True)
        except Exception:
            return False

    # 尝试创建测试文件
    try:
        test_file = path / '.write_test'
        test_file.touch()
        test_file.unlink()
        return True
    except Exception:
        return False


def ensure_directory(path: Path) -> bool:
    """确保目录存在

    Args:
        path: 目录路径

    Returns:
        bool: True 如果成功或已存在
    """
    try:
        path.mkdir(parents=True, exist_ok=True)
        return True
    except Exception:
        return False
