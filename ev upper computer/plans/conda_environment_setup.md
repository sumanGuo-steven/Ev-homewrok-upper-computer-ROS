# ROV 上位机 Conda 环境配置方案

## 环境规格

| 项目 | 规格 |
|------|------|
| 环境名称 | `rov_env` |
| Python 版本 | 3.10 |
| 包管理器 | Conda (Miniconda) |
| 主要通道 | conda-forge |

## 核心依赖

| 库名 | 用途 | 备注 |
|------|------|------|
| pyserial | 串口通信 | 跨平台串口数据流处理 |
| PySide6 | GUI 框架 | Qt 官方 Python 绑定 |

---

## 执行步骤

### 步骤 1：创建 Conda 环境

```bash
# 创建名为 rov_env 的独立环境，锁定 Python 3.10
conda create -n rov_env python=3.10 -y
```

### 步骤 2：激活环境

**Windows (PowerShell):**
```powershell
conda activate rov_env
```

**Windows (CMD):**
```cmd
conda activate rov_env
```

**Linux/macOS (Bash/Zsh):**
```bash
conda activate rov_env
```

### 步骤 3：配置 Conda 通道优先级

```bash
# 设置 conda-forge 为优先通道，确保二进制包完整性
conda config --add channels conda-forge
conda config --set channel_priority strict
```

### 步骤 4：安装核心依赖

```bash
# 使用 conda-forge 安装核心库，保证跨平台二进制兼容性
conda install pyserial pyside6 -y
```

> **说明**：优先使用 `conda-forge` 通道安装，该通道提供预编译的二进制包，避免本地编译可能带来的平台依赖问题。

### 步骤 5：验证安装

```bash
python -c "import serial; import PySide6; print(f'pyserial: {serial.__version__}'); print(f'PySide6: {PySide6.__version__}')"
```

**预期输出示例：**
```
pyserial: 3.5
PySide6: 6.x.x
```

---

## 一键执行脚本

### Windows PowerShell 脚本 (`setup_env.ps1`)

```powershell
# ROV 上位机环境一键配置脚本 - Windows PowerShell 版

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
```

### Linux/macOS Bash 脚本 (`setup_env.sh`)

```bash
#!/bin/bash
# ROV 上位机环境一键配置脚本 - Linux/macOS Bash 版

echo -e "\e[36m=== ROV 上位机环境配置开始 ===\e[0m"

# 步骤 1: 创建环境
echo -e "\e[33m[1/4] 创建 Conda 环境 rov_env (Python 3.10)...\e[0m"
conda create -n rov_env python=3.10 -y

# 步骤 2: 激活环境
echo -e "\e[33m[2/4] 激活环境...\e[0m"
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate rov_env

# 步骤 3: 配置通道
echo -e "\e[33m[3/4] 配置 conda-forge 通道优先级...\e[0m"
conda config --add channels conda-forge
conda config --set channel_priority strict

# 步骤 4: 安装依赖
echo -e "\e[33m[4/4] 安装核心依赖 (pyserial, PySide6)...\e[0m"
conda install pyserial pyside6 -y

# 验证安装
echo -e "\e[36m=== 验证安装 ===\e[0m"
python -c "import serial; import PySide6; print(f'pyserial: {serial.__version__}'); print(f'PySide6: {PySide6.__version__}')"

echo -e "\e[32m\n=== 环境配置完成! ===\e[0m"
echo -e "\e[32m使用 'conda activate rov_env' 激活环境\e[0m"
```

---

## 环境管理命令速查

| 操作 | 命令 |
|------|------|
| 激活环境 | `conda activate rov_env` |
| 退出环境 | `conda deactivate` |
| 查看已安装包 | `conda list` |
| 导出环境配置 | `conda env export > environment.yml` |
| 从配置创建环境 | `conda env create -f environment.yml` |
| 删除环境 | `conda env remove -n rov_env` |

---

## 环境配置文件 (environment.yml)

```yaml
name: rov_env
channels:
  - conda-forge
  - defaults
dependencies:
  - python=3.10
  - pyserial
  - pyside6
```

**使用方式：**
```bash
conda env create -f environment.yml
```

---

## 跨平台兼容性说明

1. **conda-forge 通道优势**：提供预编译的二进制包，无需本地编译，避免平台差异
2. **PySide6**：Qt 官方维护，支持 Windows/Linux/macOS
3. **pyserial**：纯 Python 实现，天然跨平台
4. **Python 3.10**：成熟稳定版本，GUI 和通信库兼容性最佳

---

## 常见问题排查

### Q1: PowerShell 中 conda 命令无法识别
**解决方案**：确保 Miniconda 已添加到 PATH，或通过 Anaconda Prompt 执行

### Q2: PySide6 导入失败
**解决方案**：检查是否在正确的环境中执行，运行 `conda activate rov_env` 后重试

### Q3: 串口权限问题 (Linux)
**解决方案**：将用户加入 dialout 组
```bash
sudo usermod -a -G dialout $USER
# 需要重新登录生效
```
