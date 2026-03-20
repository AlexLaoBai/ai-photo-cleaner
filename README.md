# AI Photo Cleaner 🤖📸

AI智能清理重复照片 - 使用 Python + AI 技术自动识别和清理相册中的重复照片。

## 功能特性

- 🔍 **智能识别** - 使用图像感知哈希算法检测重复/相似照片
- 🧠 **AI 增强** - 结合深度学习模型进行高精度相似度判断
- 📊 **批量处理** - 支持文件夹批量扫描和分析
- 🗑️ **安全删除** - 预览后可选择删除或移动到回收站
- 📝 **详细报告** - 生成清理报告，记录操作历史

## 安装

```bash
pip install -r requirements.txt
```

## 使用方法

### 基本用法

```python
from photo_cleaner import PhotoCleaner

# 初始化清理器
cleaner = PhotoCleaner()

# 扫描照片目录
results = cleaner.scan_directory("/path/to/your/photos")

# 预览重复照片组
cleaner.preview_duplicates(results)

# 执行清理（移动到回收站）
cleaner.cleanup(results, action="move_to_trash")
```

### 命令行使用

```bash
python main.py --path /path/to/photos --threshold 0.9
```

## 技术原理

1. **感知哈希 (Perceptual Hash)** - 计算图像的 pHash 值
2. **结构相似性 (SSIM)** - 使用 PSNR 和 SSIM 算法
3. **深度学习特征** - 使用 ResNet 提取图像特征进行比对
4. **自适应阈值** - 根据图像内容动态调整相似度阈值

## 项目结构

```
ai-photo-cleaner/
├── photo_cleaner/      # 核心模块
│   ├── __init__.py
│   ├── hasher.py       # 图像哈希算法
│   ├── comparator.py   # 相似度比对
│   └── cleaner.py      # 清理逻辑
├── tests/              # 测试用例
├── examples/           # 使用示例
├── main.py             # 命令行入口
├── requirements.txt    # 依赖
└── README.md
```

## 配置

可配置文件 `config.yaml`：

```yaml
scan:
  recursive: true
  extensions: [".jpg", ".jpeg", ".png", ".heic", ".webp"]
  
detection:
  threshold: 0.85
  use_ai_model: true
  
cleanup:
  move_to_trash: true
  backup_before_delete: true
```

## License

MIT License
