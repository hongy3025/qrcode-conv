# QR 码转 ASCII 转换器

一个 Python CLI 工具，通过解码并重新生成 QR 码矩阵将 QR 码图像转换为 ASCII 艺术。

## 功能特性

- 使用 OpenCV 从图像中解码 QR 码
- 从解码的文本重新生成 QR 码矩阵
- 使用两种显示模式将矩阵转换为 ASCII 艺术：
  - **半块模式**（默认）：使用半块字符的紧凑表示
  - **全块模式**：使用全块字符的更宽表示
- 可选的颜色反转
- 输出到文件或控制台

## 安装

```bash
uv sync
```

## 使用方法

### 基本用法

```bash
uv run hello-cli <image_path>
```

### 选项

```bash
uv run hello-cli <image_path> [OPTIONS]

选项:
  -i, --invert          反转颜色（白色变为黑色）
  -m, --mode <half|full>  显示模式：'half'（紧凑）或 'full'（更宽）
                          [默认：half]
  -o, --output <file>   输出文件（可选）
  -h, --help            显示此消息并退出
```

### 示例

```bash
# 基本转换
uv run hello-cli qr1.png

# 反转颜色
uv run hello-cli qr1.png --invert

# 使用全块模式
uv run hello-cli qr1.png --mode full

# 输出到文件
uv run hello-cli qr1.png --output output.txt
```

### 直接执行

```bash
uv run python main.py <image_path> [OPTIONS]
```

## 输出示例

### 半块模式（默认）
```
  ▀▄▀▄  
▀▄▀▄▀▄▀▄
▀▄▀▄▀▄▀▄
  ▀▄▀▄  
```

### 全块模式
```
    
  ██
  ██
    
```

## 项目结构

```
.
├── main.py              # 入口点
├── qr_to_ascii.py       # 核心 QR 码处理逻辑
├── pyproject.toml       # 项目配置和依赖
├── uv.lock              # 依赖锁定文件
├── README.md            # 此文件
├── AGENTS.md            # AI 代理指令
├── qr1.png              # 示例 QR 码图像
├── qr2.png              # 示例 QR 码图像
└── tests/               # 测试目录（如果存在）
```

## 依赖项

- **numpy**: 数值计算
- **opencv-python-headless**: QR 码解码
- **pillow**: 图像处理
- **pyzbar**: 替代 QR 码解码
- **qrcode[pil]**: QR 码生成

## 开发

### 代码格式化和检查

```bash
uv run ruff check . && uv run ruff format . --check
```

### 运行测试

```bash
uv run pytest
uv run pytest -v
uv run pytest --cov=. --cov-report=term-missing
```

## 许可证

MIT
