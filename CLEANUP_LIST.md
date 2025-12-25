# 项目清理说明

## 可以删除的文件

### 测试文件 (test_*.py)
- `test_ai_analysis.py`
- `test_ai_simple.py`
- `test_blacklist.py` 
- `test_continuous_gpu.py`
- `test_force_gpu.py`
- `test_gpu_runtime.py`
- `test_json_fix.py`
- `test_json_parser.py`
- `test_new_prompt.py`
- `test_sandwich.py`

### 备份文件
- `cleaner_core.py.backup`
- `cleaner_core_v1.py.backup`

### 临时报告文件
- `cleanup_report_20251223_145944.csv`
- `cleanup_report_20251223_150008.csv`
- `cleanup_report_20251223_150146.csv`
- `cleanup_report_20251223_150309.csv`
- `cleanup_report_20251223_151416.csv`

### 调试/辅助脚本
- `debug_cleaner_core.py`
- `check_cuda_libs.py`
- `check_layers.py`
- `find_dlls.py`
- `install_cuda_from_source.py`

### 可选保留 (用于验证)
- `check_gpu.py` - 验证 GPU 是否工作
- `check_cuda_support.py` - 检查 CUDA 支持

### 编译/打包临时目录
- `build/` - PyInstaller 临时文件
- `__pycache__/` - Python 缓存
- `dist/` 内的旧文件 (如果重新打包)

## 核心文件 (保留)
- `main_ui.py` - 主程序
- `cleaner_core.py` - 核心逻辑
- `build.py` - 打包脚本
- `requirements.txt` - 依赖列表
- `build_instruction.md` - 构建说明
- `run_gpu.bat`, `run_cpu.bat` - 启动脚本
- `AI_分析改进说明.md`, `JSON解析修复说明.md`, `策略对比.md` - 文档
- `models/` - AI 模型目录
- `venv_gpu/`, `venv_gpu_312/` - 虚拟环境
- `.git/` - 版本控制
- `AI-Smart-Cleaner.spec` - PyInstaller 配置
