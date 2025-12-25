@echo off
chcp 65001 >nul
echo ========================================
echo   AI Smart Cleaner - CPU 模式
echo ========================================
echo.

REM 检查虚拟环境是否存在
if exist "venv_gpu\Scripts\python.exe" (
    echo [✓] 检测到 Python 虚拟环境
    goto :run_program
)

echo [!] 未检测到虚拟环境,开始自动安装...
echo.
echo 这是首次运行,需要创建 Python 虚拟环境
echo 安装过程约需 2-3 分钟,仅需执行一次!
echo.
pause

REM 检查 Python 是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [✗] 错误: 未检测到 Python!
    echo.
    echo 请先安装 Python 3.10 或更高版本:
    echo https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo [1/3] 创建 Python 虚拟环境...
python -m venv venv_gpu
if errorlevel 1 (
    echo [✗] 虚拟环境创建失败!
    pause
    exit /b 1
)
echo [✓] 虚拟环境创建成功

echo.
echo [2/3] 激活虚拟环境...
call venv_gpu\Scripts\activate.bat
echo [✓] 环境已激活

echo.
echo [3/3] 安装依赖包...
pip install flet send2trash pyinstaller llama-cpp-python -q
if errorlevel 1 (
    echo [✗] 依赖安装失败!
    pause
    exit /b 1
)
echo [✓] 依赖安装完成

echo.
echo ========================================
echo   环境配置完成! 
echo ========================================
echo.
echo 正在启动程序...
echo.

:run_program
REM 激活虚拟环境
call venv_gpu\Scripts\activate.bat

REM 检查模型文件
if not exist "models\qwen2.5-1.5b-instruct-q4_k_m.gguf" (
    echo.
    echo [!] 警告: 未检测到 AI 模型文件!
    echo.
    echo 请下载模型文件并放入 models 目录:
    echo 文件名: qwen2.5-1.5b-instruct-q4_k_m.gguf
    echo.
    echo 下载地址:
    echo - Hugging Face: https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF
    echo - ModelScope: https://modelscope.cn/models/Qwen/Qwen2.5-1.5B-Instruct-GGUF
    echo.
    echo 按任意键继续 ^(程序会启动但 AI 功能不可用^)
    pause
)

REM 运行主程序
echo 使用环境: Python (CPU-only)
echo 注意: CPU 模式推理速度较慢
echo.
python main_ui.py

REM 程序退出后暂停
echo.
pause
