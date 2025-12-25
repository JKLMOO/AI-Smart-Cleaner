"""
检查 llama-cpp-python 的 CUDA 支持情况
"""
import sys

try:
    from llama_cpp import llama_cpp
    
    print("=== llama-cpp-python 后端信息 ===")
    print(f"llama-cpp-python 安装路径: {llama_cpp.__file__}")
    
    # 检查是否支持 CUDA
    print("\n=== 检查 CUDA 支持 ===")
    
    # 尝试获取后端信息
    try:
        # 在新版本中,可以通过 llama_backend_init 检查
        print("尝试初始化 llama backend...")
        llama_cpp.llama_backend_init()
        print("Backend 初始化成功")
        
        # 检查是否有 GPU 支持的函数
        has_cuda = hasattr(llama_cpp, 'llama_supports_gpu_offload')
        print(f"是否有 GPU offload 函数: {has_cuda}")
        
        if has_cuda:
            supports_gpu = llama_cpp.llama_supports_gpu_offload()
            print(f"支持 GPU offload: {supports_gpu}")
        
    except Exception as e:
        print(f"检查失败: {e}")
    
    # 检查编译选项
    print("\n=== 可用的常量/标志 ===")
    cuda_related = [attr for attr in dir(llama_cpp) if 'cuda' in attr.lower() or 'gpu' in attr.lower()]
    if cuda_related:
        print("CUDA/GPU 相关属性:")
        for attr in cuda_related:
            print(f"  - {attr}")
    else:
        print("未找到 CUDA/GPU 相关属性")
        
except ImportError as e:
    print(f"无法导入 llama_cpp: {e}")
    sys.exit(1)
