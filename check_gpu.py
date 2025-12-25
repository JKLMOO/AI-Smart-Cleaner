import os
import sys
import site

# 尝试自动添加 NVIDIA 库路径
def add_nvidia_paths():
    try:
        site_packages = site.getsitepackages()
        for sp in site_packages:
            nvidia_dir = os.path.join(sp, 'nvidia')
            if os.path.exists(nvidia_dir):
                for root, dirs, files in os.walk(nvidia_dir):
                    if 'bin' in dirs:
                        bin_path = os.path.join(root, 'bin')
                        os.add_dll_directory(bin_path)
                        os.environ['PATH'] = bin_path + os.pathsep + os.environ['PATH']
    except Exception as e:
        print(f"Warning: Failed to add NVIDIA paths: {e}")

add_nvidia_paths()

from llama_cpp import Llama

print("正在检查 llama-cpp-python 是否支持 GPU...")

try:
    # 创建一个 dummy 模型加载尝试，或者只是打印 backend 信息
    # 注意：我们需要一个实际的模型文件来初始化 Llama，否则它会报错。
    # 我们使用项目中已有的模型。
    
    model_path = ""
    # 寻找模型
    possible_paths = [
        "models/qwen2.5-1.5b-instruct-q4_k_m.gguf",
        "qwen2.5-1.5b-instruct-q4_k_m.gguf"
    ]
    
    for p in possible_paths:
        if os.path.exists(p):
            model_path = p
            break
            
    if not model_path:
        print("错误: 未找到模型文件，无法测试 GPU。")
        exit(1)

    print(f"使用模型: {model_path}")
    print("正在初始化 Llama (n_gpu_layers=-1, verbose=True)...")
    
    # 开启 verbose=True 以查看底层日志
    llm = Llama(model_path=model_path, n_gpu_layers=-1, verbose=True)
    
    print("\n初始化完成。请检查上方的日志输出。")
    print("如果在日志中看到 'BLAS = 1' 和 'CUDA = 1'，说明 GPU 加速已启用。")
    print("如果看到 'BLAS = 0' 或 'CUDA = 0'，说明正在使用纯 CPU。")

except Exception as e:
    print(f"发生错误: {e}")
