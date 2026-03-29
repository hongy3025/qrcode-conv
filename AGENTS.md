# AGENTS.md

本文件为在该仓库中工作的 AI 代理提供指导。

## 项目概述

一个使用 uv 作为包管理器的 Python CLI 应用，用于将 QR 码图像转换为 ASCII 艺术。项目通过解码现有 QR 码并重新生成矩阵来创建 ASCII 表示。

## 构建、检查和测试命令

```bash
# 安装依赖
uv sync

# 运行 CLI 应用
uv run hello-cli <image_path> [--invert] [--mode half|full] [--output <file>]

# 直接运行 main.py
uv run python main.py

# 使用 ruff 进行代码检查
uv run ruff check .

# 使用 ruff 格式化代码
uv run ruff format .

# 同时检查代码和格式化
uv run ruff check . && uv run ruff format . --check

# 运行测试（如果存在）
uv run pytest

# 运行单个测试文件
uv run pytest tests/test_file.py

# 运行单个测试用例
uv run pytest tests/test_file.py::test_function_name

# 以详细模式运行测试
uv run pytest -v

# 运行带覆盖率分析的测试
uv run pytest --cov=. --cov-report=term-missing
```

## 代码风格指南

### 导入
- 首先使用标准库导入，然后使用第三方库导入
- 用空行分隔不同组
- 使用绝对导入而非相对导入
- 示例：
  ```python
  import argparse
  import sys
  
  import cv2
  import qrcode
  ```

### 格式化
- 行长度：最大 100 个字符（在 pyproject.toml 中配置）
- 字符串使用双引号（在 pyproject.toml 中配置）
- 使用空格进行缩进（每级 2 个空格）
- 使用 ruff 进行代码检查和格式化

### 类型提示
- 为函数参数和返回值添加类型提示
- 对于可能为 None 的值使用 `Optional[T]`
- 对于集合使用 `List[T]` 或 `dict[str, T]`
- 示例：
  ```python
  def decode_qr_image(image_path: str) -> Optional[str]:
      ...
  ```

### 命名约定
- 函数和变量：snake_case（蛇形命名法）
- 类：PascalCase（帕斯卡命名法）
- 常量：UPPER_SNAKE_CASE（大写蛇形命名法）
- 私有方法/变量：使用前缀单下划线

### 错误处理
- 对可能失败的操作使用 try/except 块
- 尽可能捕获具体异常
- 记录错误或返回有意义的错误消息
- 在致命错误时以非零状态退出
- 示例：
  ```python
  try:
      result = get_qr_ascii(args.image, args.invert, args.mode)
  except Exception as e:
      print(f"Error: {e}", file=sys.stderr)
      sys.exit(1)
  ```

### 文档
- 为所有公共函数和类添加文档字符串
- 使用 Google 或 NumPy 风格的文档字符串
- 包含描述、参数和返回值部分
- 示例：
  ```python
  def matrix_to_ascii(matrix, invert=False, mode="half"):
      """
      将布尔矩阵转换为 ASCII 艺术。
      
      Args:
          matrix: 布尔矩阵（True 为黑色，False 为白色）
          invert: 是否反转颜色
          mode: 显示模式（"half" 或 "full"）
      
      Returns:
          ASCII 艺术字符串表示
      """
  ```

### 项目结构
- **main.py**：包含 `main()` 函数的入口点
- **qr_to_ascii.py**：QR 码处理的核心功能
- **pyproject.toml**：项目配置和依赖
- **uv.lock**：依赖锁定文件
- **tests/**：测试目录（如需要则创建）

### 测试指南
- 使用 pytest 作为测试框架
- 将测试文件命名为 `test_*.py`
- 将测试函数命名为 `test_*`
- 保持测试独立且相互隔离
- 使用 fixtures 共享测试数据
- 力求对边界情况有良好覆盖

### 依赖管理
- 使用 `uv add <package>` 添加运行时依赖
- 使用 `uv add --dev <package>` 添加开发依赖
- 保持依赖精简且文档完善
- 定期更新依赖以确保安全性和兼容性

### 运行测试
```bash
# 运行所有测试
uv run pytest

# 运行特定测试文件
uv run pytest tests/

# 运行单个测试
uv run pytest tests/test_file.py::test_function_name

# 运行带详细输出的测试
uv run pytest -v

# 运行带覆盖率分析的测试
uv run pytest --cov=. --cov-report=term-missing
```

### 编写测试示例
```python
import pytest
from qr_to_ascii import matrix_to_ascii

def test_matrix_to_ascii_basic():
    matrix = [[True, False], [False, True]]
    result = matrix_to_ascii(matrix, mode="full")
    assert "██" in result
```

## 常见任务

### 添加新功能
1. 在 `qr_to_ascii.py` 中添加新的功能函数
2. 编写相应的测试用例
3. 运行 `uv run ruff check . && uv run ruff format . --check` 确保代码质量
4. 更新文档字符串

### 调试问题
1. 使用 `uv run python -m pdb main.py <args>` 进行交互式调试
2. 添加 print 语句临时调试
3. 检查异常堆栈跟踪

### 运行 CLI 工具
```bash
# 基本用法
uv run hello-cli qr1.png

# 反转颜色
uv run hello-cli qr1.png --invert

# 使用 full 模式
uv run hello-cli qr1.png --mode full

# 输出到文件
uv run hello-cli qr1.png --output output.txt
```