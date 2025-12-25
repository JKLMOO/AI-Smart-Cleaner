# AI Smart Cleaner

基于 Qwen2.5 本地大模型的智能 C 盘清理工具

[English](README_EN.md) | 简体中文

## ✨ 特性

- 🤖 **本地 AI 分析**: 使用 Qwen2.5 模型智能判断文件是否可以安全删除
- 🚀 **GPU 加速**: 支持 NVIDIA GPU 加速,分析速度提升 5-10 倍
- 🛡️ **安全保护**: 多重安全机制,黑名单保护系统关键文件
- 🗑️ **回收站清理**: 文件移动到回收站而非永久删除,可随时恢复
- 📊 **智能扫描**: 自动扫描用户目录和程序数据,发现大文件
- 📋 **审计报告**: 导出 CSV 报告,方便人工复核
- 🎨 **现代化 UI**: 基于 Flet 的美观界面

## 📸 截图

(待添加截图)

## 🚀 快速开始

### 前置要求

- Windows 10/11 (64位)
- Python 3.10+ ([下载](https://www.python.org/downloads/))
  - 安装时请勾选 "Add Python to PATH"
- (可选) NVIDIA 显卡用于 GPU 加速

### 安装步骤

1. **克隆仓库**
   ```bash
   git clone https://github.com/YOUR_USERNAME/AI-Smart-Cleaner.git
   cd AI-Smart-Cleaner
   ```

2. **下载 AI 模型**
   
   由于文件大小限制,需要手动下载 Qwen2.5 模型:
   - [Hugging Face](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF)
   - [ModelScope](https://modelscope.cn/models/Qwen/Qwen2.5-1.5B-Instruct-GGUF)
   
   下载 `qwen2.5-1.5b-instruct-q4_k_m.gguf` (约 1GB) 并放入 `models/` 目录

3. **启动程序**
   
   **GPU 模式** (推荐,有 NVIDIA 显卡):
   ```bash
   双击 run_gpu.bat
   ```
   
   **CPU 模式** (无显卡或显卡不支持):
   ```bash
   双击 run_cpu.bat
   ```
   
   首次运行会自动安装环境,约需 3-5 分钟

## 📖 使用说明

详细使用说明请查看 [README.md](README.md)

## 🛡️ 安全机制

- **黑名单保护**: 自动跳过 `C:\Windows\System32` 等系统目录
- **关键文件保护**: 永不删除 `kernel32.dll`, `explorer.exe` 等核心文件
- **路径优先判断**: AI 优先根据路径特征判断,避免误删
- **回收站机制**: 所有删除操作移动到回收站,可随时恢复

## 🔧 技术栈

- **前端**: Flet (Python UI 框架)
- **AI 模型**: Qwen2.5-1.5B-Instruct (GGUF 格式)
- **推理引擎**: llama-cpp-python (支持 CPU/GPU)
- **打包工具**: PyInstaller

## 📦 打包为 EXE

```bash
venv_gpu_312\Scripts\activate
python build.py
```

生成的可执行文件: `dist/AI-Smart-Cleaner.exe`

## 🤝 贡献

欢迎提交 Issue 和 Pull Request!

## 📄 许可证

本项目基于 Apache 2.0 许可证开源。AI 模型 Qwen2.5 由阿里巴巴提供。

## ⚠️ 免责声明

本工具仅供学习和研究使用。虽然有多重安全保护机制,但仍建议:
- 首次使用时导出报告人工复核
- 重要数据定期备份
- 谨慎处理风险等级 >5 的文件

## 💡 致谢

- [Qwen2.5](https://github.com/QwenLM/Qwen2.5) - 阿里巴巴的开源大语言模型
- [llama-cpp-python](https://github.com/abetlen/llama-cpp-python) - Python 绑定
- [Flet](https://flet.dev/) - 跨平台 UI 框架
