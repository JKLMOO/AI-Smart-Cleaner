# 构建指南 (Build Instructions)

## 1. 准备模型文件
由于 GitHub 文件大小限制,你需要手动下载 Qwen2.5 的 GGUF 模型。

1.  访问 Hugging Face 或 ModelScope 下载 `Qwen2.5-1.5B-Instruct-GGUF` 模型。
2.  推荐下载 `qwen2.5-1.5b-instruct-q4_k_m.gguf` 版本(平衡速度与精度)。
3.  将下载的 `.gguf` 文件重命名为 `qwen2.5-1.5b-instruct-q4_k_m.gguf`。
4.  将该文件放置在 `models` 目录下。

## 2. 安装依赖
打开终端,运行:
```bash
pip install -r requirements.txt
```

### 启用 GPU 加速 (可选但推荐)
您的 `nvidia-smi` 显示驱动支持 CUDA,但系统未找到 `nvcc` 编译器。为了最简单地启用 GPU 加速,我们推荐安装**预编译版本**,这样无需安装庞大的 CUDA Toolkit。

#### Python 3.11 及以下版本

1.  卸载当前的 CPU 版本:
    ```bash
    pip uninstall llama-cpp-python -y
    ```
2.  安装支持 CUDA 12.x 的预编译版本:
    ```bash
    pip install llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cu124 --upgrade --force-reinstall --no-cache-dir
    ```

#### Python 3.12 环境 (重要!)

Python 3.12 需要使用不同的安装方式:

1.  卸载当前版本(如果已安装):
    ```bash
    pip uninstall llama-cpp-python -y
    ```
2.  **使用 --index-url** (而非 --extra-index-url):
    ```bash
    pip install llama-cpp-python --index-url https://abetlen.github.io/llama-cpp-python/whl/cu124
    ```
    > **关键**: 必须使用 `--index-url`,否则会回退到源代码编译 CPU 版本!

3.  验证 GPU 支持:
    ```bash
    python check_cuda_support.py
    ```
    应该看到: `支持 GPU offload: True`

## 3. 运行程序
```bash
python main_ui.py
```

## 4. 打包为 EXE
为了确保 GPU 加速功能在打包后正常工作,我们需要将 NVIDIA 的运行库文件一起打包。

运行以下命令进行打包:
```bash
python build.py
```

该脚本会自动:
1. 搜索系统中的 NVIDIA CUDA/cuBLAS/cuDNN 动态库
2. 将它们打包进 EXE 的 `nvidia_dlls` 目录
3. 将模型文件打包进 `models` 目录

打包完成后,可执行文件位于 `dist/AI-Smart-Cleaner.exe`。
