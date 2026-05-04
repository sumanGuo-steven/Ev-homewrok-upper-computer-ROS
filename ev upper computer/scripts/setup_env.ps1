# ROV 上位机环境一键配置脚本 - Windows PowerShell 版
# 使用方法: 在 PowerShell 中执行 .\setup_env.ps1

Write-Host "=== ROV 上位机环境配置开始 ===" -ForegroundColor Cyan

# 步骤 1: 创建环境
Write-Host "`n[1/4] 创建 Conda 环境 rov_env (Python 3.10)..." -ForegroundColor Yellow
conda create -n rov_env python=3.10 -y

# 步骤 2: 激活环境
Write-Host "`n[2/4] 激活环境..." -ForegroundColor Yellow
conda activate rov_env

# 步骤 3: 配置通道
Write-Host "`n[3/4] 配置 conda-forge 通道优先级..." -ForegroundColor Yellow
conda config --add channels conda-forge
conda config --set channel_priority strict

# 步骤 4: 安装依赖
Write-Host "`n[4/4] 安装核心依赖 (pyserial, PySide6)..." -ForegroundColor Yellow
conda install pyserial pyside6 -y

# 验证安装
Write-Host "`n=== 验证安装 ===" -ForegroundColor Cyan
python -c "import serial; import PySide6; print(f'pyserial: {serial.__version__}'); print(f'PySide6: {PySide6.__version__}')"

Write-Host "`n=== 环境配置完成! ===" -ForegroundColor Green
Write-Host "使用 'conda activate rov_env' 激活环境" -ForegroundColor Green
