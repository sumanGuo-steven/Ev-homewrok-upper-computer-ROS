# 串口通信模块设计方案

## 概述

为灯光控制程序添加串口通信功能，通过 CH340 芯片发送控制指令：
- 开灯指令：`AA 01 55`
- 关灯指令：`AA 00 55`

## 通信参数

| 参数 | 值 |
|------|-----|
| 波特率 | 115200 |
| 数据位 | 8 |
| 停止位 | 1 |
| 校验位 | 无 (None) |
| 流控制 | 无 |

## 架构设计

```mermaid
classDiagram
    class SerialManager {
        -QSerialPort serial_port
        -bool is_connected
        +connect port_name: bool
        +disconnect void
        +send_command command: bool
        +get_available_ports list
        +is_connected bool
        signal connected
        signal disconnected
        signal error_occurred message
    }
    
    class SerialConfigDialog {
        -QComboBox port_combo
        -QPushButton connect_btn
        -QLabel status_label
        +get_selected_port str
        +update_port_list void
    }
    
    class ConnectionStatusWidget {
        -QLabel status_indicator
        -QLabel status_text
        +set_connected is_connected void
    }
    
    class LightControlWindow {
        -SerialManager serial_manager
        -ConnectionStatusWidget connection_status
        +_setup_serial void
        +_on_turn_on_clicked void
        +_on_turn_off_clicked void
        +_show_serial_config_dialog void
    }
    
    LightControlWindow --> SerialManager
    LightControlWindow --> ConnectionStatusWidget
    LightControlWindow --> SerialConfigDialog
```

## 模块结构

```
src/
├── core/
│   ├── __init__.py
│   └── serial_manager.py      # 串口管理器
├── ui/
│   ├── __init__.py
│   ├── light_control_window.py  # 主窗口（修改）
│   └── serial_config_dialog.py  # 串口配置对话框
└── widgets/
    ├── __init__.py
    ├── connection_status.py     # 连接状态组件（新增）
    └── ...其他现有组件
```

## 指令协议

### 发送指令格式

| 指令 | 十六进制 | 说明 |
|------|----------|------|
| 开灯 | `AA 01 55` | 帧头 + 命令 + 帧尾 |
| 关灯 | `AA 00 55` | 帧头 + 命令 + 帧尾 |

### 指令结构说明

```
┌──────────┬──────────┬──────────┐
│  帧头    │  命令    │  帧尾    │
│  0xAA    │  0x01/00 │  0x55    │
└──────────┴──────────┴──────────┘
   1字节      1字节      1字节
```

## 用户交互流程

```mermaid
flowchart TD
    A[程序启动] --> B[显示主界面]
    B --> C{串口已连接?}
    C -->|否| D[显示未连接状态]
    C -->|是| E[显示已连接状态]
    D --> F[点击设置按钮]
    F --> G[打开串口配置对话框]
    G --> H[选择串口]
    H --> I[点击连接]
    I --> J{连接成功?}
    J -->|是| K[关闭对话框]
    K --> E
    J -->|否| L[显示错误信息]
    L --> H
    E --> M[点击开灯按钮]
    E --> N[点击关灯按钮]
    M --> O[发送 AA 01 55]
    N --> P[发送 AA 00 55]
    O --> Q[更新UI状态]
    P --> Q
```

## 界面修改

### 主窗口布局调整

```
┌──────────────────────────────────────────────────────────────┐
│                                                      ⚙️ 设置  │
│                                                              │
│                     ┌────────────────┐                       │
│                     │    💡 灯光控制   │                       │
│                     │                │                       │
│                     │    🟢 已连接    │  ← 新增连接状态        │
│                     │                │                       │
│                     │  [  开灯  ]    │                       │
│                     │  [  关灯  ]    │                       │
│                     └────────────────┘                       │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

### 串口配置对话框

```
┌─────────────────────────────────┐
│       串口配置                   │
├─────────────────────────────────┤
│                                 │
│  串口:  [COM3        ▼]         │
│                                 │
│  状态:  ● 未连接                 │
│                                 │
│         [连接]    [取消]         │
│                                 │
└─────────────────────────────────┘
```

## 错误处理

### 错误类型

1. **串口打开失败**
   - 串口被其他程序占用
   - 串口不存在
   - 权限不足

2. **发送失败**
   - 连接断开
   - 写入超时

### 错误处理策略

```mermaid
flowchart TD
    A[发送指令] --> B{串口已连接?}
    B -->|否| C[返回错误: 未连接]
    B -->|是| D[写入数据]
    D --> E{写入成功?}
    E -->|是| F[返回成功]
    E -->|否| G[检查错误类型]
    G --> H[更新连接状态]
    H --> I[显示错误提示]
    I --> J[返回错误]
```

## 依赖

需要添加 `pyserial` 库用于串口通信：

```bash
pip install pyserial
```

PySide6 已内置 `QtSerialPort` 模块，也可以选择使用：
```bash
pip install PySide6-QtSerialPort
```

推荐使用 PySide6 的 `QtSerialPort` 模块，与现有 GUI 框架集成更好。

## 实现步骤

### 步骤 1: 创建串口管理器

创建 `src/core/serial_manager.py`，实现：
- 串口连接/断开
- 指令发送
- 信号通知

### 步骤 2: 创建连接状态组件

创建 `src/widgets/connection_status.py`，实现：
- 可视化连接状态指示
- 点击打开配置对话框

### 步骤 3: 创建串口配置对话框

创建 `src/ui/serial_config_dialog.py`，实现：
- 串口列表显示
- 连接/断开操作
- 状态反馈

### 步骤 4: 修改主窗口

修改 `src/ui/light_control_window.py`：
- 集成串口管理器
- 添加连接状态组件
- 修改按钮点击处理逻辑

### 步骤 5: 更新模块导出

更新 `__init__.py` 文件，导出新模块。

## 测试计划

1. **单元测试**
   - 串口管理器连接/断开测试
   - 指令发送测试

2. **集成测试**
   - UI 与串口模块集成测试
   - 错误处理测试

3. **硬件测试**
   - 使用实际 CH340 设备测试
   - 验证指令正确发送
