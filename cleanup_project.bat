@echo off
echo ========================================
echo   AI Smart Cleaner - 项目清理工具
echo ========================================
echo.
echo 此脚本将删除以下文件:
echo - 所有测试文件 (test_*.py)
echo - 备份文件 (*.backup)
echo - 临时报告 (cleanup_report_*.csv)
echo - 调试脚本
echo - 编译临时目录
echo.
echo 核心文件不会被删除。
echo.
pause

echo.
echo 开始清理...
echo.

REM 删除测试文件
echo [1/6] 删除测试文件...
del /Q test_*.py 2>nul
echo   ✓ 测试文件已删除

REM 删除备份文件
echo [2/6] 删除备份文件...
del /Q *.backup 2>nul
echo   ✓ 备份文件已删除

REM 删除临时报告
echo [3/6] 删除临时报告...
del /Q cleanup_report_*.csv 2>nul
echo   ✓ 临时报告已删除

REM 删除调试/辅助脚本
echo [4/6] 删除调试和辅助脚本...
del /Q debug_cleaner_core.py 2>nul
del /Q check_cuda_libs.py 2>nul
del /Q check_layers.py 2>nul
del /Q find_dlls.py 2>nul
del /Q install_cuda_from_source.py 2>nul
echo   ✓ 调试脚本已删除

REM 删除 __pycache__ 目录
echo [5/6] 删除 Python 缓存...
if exist __pycache__ (
    rmdir /S /Q __pycache__
    echo   ✓ Python 缓存已删除
) else (
    echo   - 无缓存目录
)

REM 删除 build 目录
echo [6/6] 删除构建临时文件...
if exist build (
    rmdir /S /Q build
    echo   ✓ 构建目录已删除
) else (
    echo   - 无构建目录
)

echo.
echo ========================================
echo   清理完成!
echo ========================================
echo.
echo 保留的验证工具:
echo - check_gpu.py (验证 GPU 功能)
echo - check_cuda_support.py (检查 CUDA 支持)
echo.
echo 如需删除这些文件,请手动删除。
echo.
pause
