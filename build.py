import os
import site
import sys
import shutil
import subprocess

def get_nvidia_dll_paths():
    paths = []
    # 尝试从 site-packages 寻找
    try:
        site_packages = site.getsitepackages()
    except AttributeError:
        # 在某些虚拟环境下 site.getsitepackages() 可能不可用
        from distutils.sysconfig import get_python_lib
        site_packages = [get_python_lib()]
        
    for sp in site_packages:
        nvidia_dir = os.path.join(sp, 'nvidia')
        if os.path.exists(nvidia_dir):
            print(f"检查 NVIDIA 目录: {nvidia_dir}")
            for root, dirs, files in os.walk(nvidia_dir):
                # 检查 bin 或 lib 目录
                if os.path.basename(root) in ['bin', 'lib']:
                    if any(f.lower().endswith('.dll') for f in os.listdir(root)):
                        paths.append(root)
    
    # 额外检查常见的 CUDA 安装路径（如果 site-packages 没找到）
    cuda_path = os.environ.get('CUDA_PATH')
    if cuda_path and os.path.exists(os.path.join(cuda_path, 'bin')):
        paths.append(os.path.join(cuda_path, 'bin'))
        
    return list(set(paths))

def build():
    print("正在准备构建...")
    
    # 1. 收集 NVIDIA DLL 路径
    dll_dirs = get_nvidia_dll_paths()
    print(f"找到 NVIDIA 相关目录: {dll_dirs}")
    
    # 2. 构建 PyInstaller 命令
    add_data_args = []
    
    # 添加模型文件
    model_filename = "qwen2.5-1.5b-instruct-q4_k_m.gguf"
    model_sources = [
        os.path.join("models", model_filename),
        model_filename
    ]
    
    found_model = False
    for src in model_sources:
        if os.path.exists(src):
            print(f"找到模型文件: {src}")
            add_data_args.extend(['--add-data', f'{src};models'])
            found_model = True
            break
    
    if not found_model:
        print("警告: 未找到模型文件，打包后的程序可能无法运行 AI 功能。")
    
    # 添加 NVIDIA DLLs
    for d in dll_dirs:
        print(f"正在添加来自 {d} 的 DLLs...")
        # PyInstaller 可以直接添加整个目录下的二进制文件
        # 或者我们继续按文件添加以确保精确
        for f in os.listdir(d):
            if f.lower().endswith('.dll'):
                full_path = os.path.join(d, f)
                add_data_args.extend(['--add-binary', f'{full_path};nvidia_dlls'])

    cmd = [
        "pyinstaller",
        "--noconfirm",
        "--onefile",
        "--windowed",
        "--name", "AI-Smart-Cleaner",
        "--clean",
        "main_ui.py"
    ] + add_data_args
    
    print("执行打包命令 (这可能需要几分钟)...")
    try:
        subprocess.check_call(cmd)
        print("\n构建完成！")
        print(f"可执行文件位于: {os.path.abspath('dist/AI-Smart-Cleaner.exe')}")
    except subprocess.CalledProcessError as e:
        print(f"\n构建失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    build()


if __name__ == "__main__":
    build()
