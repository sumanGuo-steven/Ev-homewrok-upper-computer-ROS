# 灯光控制界面设计方案 v2

## 概述

设计一个全屏的灯光控制界面，开灯时屏幕边缘泛起淡淡的金色光晕，营造温暖、沉浸式的视觉体验。

---

## 视觉效果概念

### 关灯状态
```
┌──────────────────────────────────────────────────────────────┐
│                                                              │
│                                                              │
│                                                              │
│                                                              │
│                     ┌────────────────┐                       │
│                     │    💡 灯光控制   │                       │
│                     │                │                       │
│                     │    ⚫ 关闭      │                       │
│                     │                │                       │
│                     │  [  开灯  ]    │                       │
│                     └────────────────┘                       │
│                                                              │
│                                                              │
│                                                              │
│                                                              │
└──────────────────────────────────────────────────────────────┘
背景：深灰色 #1A1A1A
边框：无光晕
```

### 开灯状态
```
┌══════════════════════════════════════════════════════════════┐
║  ╭──────────────────────────────────────────────────────╮   ║
║  │                                                      │   ║
║  │                                                      │   ║
║  │                                                      │   ║
║  │               ┌────────────────┐                     │   ║
║  │               │    💡 灯光控制   │                     │   ║
║  │               │                │                     │   ║
║  │               │    🟡 开启      │                     │   ║
║  │               │                │                     │   ║
║  │               │  [  关灯  ]    │                     │   ║
║  │               └────────────────┘                     │   ║
║  │                                                      │   ║
║  │                                                      │   ║
║  │                                                      │   ║
║  ╰──────────────────────────────────────────────────────╯   ║
└══════════════════════════════════════════════════════════════┘
背景：深灰色 #1A1A1A
边框：金色光晕渐变，从边缘向内扩散 60-80px
```

---

## 核心视觉效果：金光边缘

### 光晕设计规格

| 属性 | 关灯状态 | 开灯状态 |
|------|----------|----------|
| 边框宽度 | 0px | 60-80px 渐变光晕 |
| 光晕颜色 | 无 | 金色 #FFD700 → 透明 |
| 光晕动画 | 无 | 开灯时从边缘向内扩散，持续 800ms |
| 背景色 | #1A1A1A | #1A1A1A（不变） |
| 整体氛围 | 冷色调、暗沉 | 暖色调、温暖 |

### 金色光晕渐变

```
边缘 (#FFD700, 100% 不透明)
    ↓
内层 (#FFD700, 60% 不透明)
    ↓
中层 (#FFA500, 30% 不透明)
    ↓
内容区 (透明, 0% 不透明)
```

### 动画效果

```mermaid
sequenceDiagram
    participant User
    participant Button
    participant Glow
    participant Indicator
    
    User->>Button: 点击开灯
    Button->>Button: 按钮变为禁用状态
    Button->>Glow: 触发光晕动画
    Glow->>Glow: 0ms: 光晕宽度 0px
    Glow->>Glow: 400ms: 光晕宽度 40px
    Glow->>Glow: 800ms: 光晕宽度 80px
    Glow->>Indicator: 更新状态指示
    Indicator->>Indicator: 显示开启状态
```

---

## 组件规格

### 窗口属性

| 属性 | 值 |
|------|-----|
| 窗口标题 | 灯光控制 |
| 窗口模式 | 全屏（可按 ESC 退出） |
| 背景色 | #1A1A1A（深灰色） |
| 窗口边框 | 无边框（Frameless） |

### 中央控制面板

| 属性 | 值 |
|------|-----|
| 尺寸 | 300 x 200 px |
| 背景 | 半透明深色 rgba(30, 30, 30, 0.8) |
| 圆角 | 16px |
| 居中 | 水平垂直居中 |

### 状态指示

| 属性 | 关灯状态 | 开灯状态 |
|------|----------|----------|
| 图标 | ⚫ 深灰色圆 | 🟡 金色发光圆 |
| 文字 | 灯光已关闭 | 灯光已开启 |
| 文字颜色 | #888888 | #FFD700 |
| 图标大小 | 48px | 48px |

### 控制按钮

| 属性 | 开灯按钮 | 关灯按钮 |
|------|----------|----------|
| 尺寸 | 140 x 50 px | 140 x 50 px |
| 默认背景 | rgba(255, 215, 0, 0.2) | rgba(100, 100, 100, 0.3) |
| 悬停背景 | rgba(255, 215, 0, 0.4) | rgba(150, 150, 150, 0.4) |
| 按下背景 | rgba(255, 215, 0, 0.6) | rgba(200, 200, 200, 0.5) |
| 禁用背景 | rgba(60, 60, 60, 0.5) | rgba(60, 60, 60, 0.5) |
| 文字颜色 | #FFD700 | #AAAAAA |
| 边框 | 2px solid #FFD700 | 2px solid #666666 |
| 圆角 | 25px | 25px |

---

## 交互逻辑

### 状态流转

```mermaid
stateDiagram-v2
    [*] --> 灯光关闭: 程序启动
    灯光关闭 --> 灯光开启: 点击开灯按钮
    灯光开启 --> 灯光关闭: 点击关灯按钮
    
    note right of 灯光关闭
        背景: 深灰色无边框光晕
        指示: 灰色圆点 + 关闭文字
        开灯按钮: 启用
        关灯按钮: 禁用
    end note
    
    note right of 灯光开启
        背景: 金色边缘光晕
        指示: 金色发光圆 + 开启文字
        开灯按钮: 禁用
        关灯按钮: 启用
    end note
```

### 按钮交互行为

| 当前状态 | 开灯按钮 | 关灯按钮 |
|----------|----------|----------|
| 灯光关闭 | 启用，金色边框 | 禁用，灰色 |
| 灯光开启 | 禁用，灰色 | 启用，灰色边框 |

### 全屏操作

| 操作 | 行为 |
|------|------|
| 程序启动 | 自动全屏显示 |
| 按 ESC 键 | 退出全屏，显示正常窗口 |
| 按 F11 键 | 切换全屏/窗口模式 |

---

## 代码架构

### 文件结构

```
src/
├── main.py                      # 程序入口
├── ui/
│   └── light_control_window.py  # 灯光控制主窗口
├── widgets/
│   ├── glow_overlay.py          # 金色光晕覆盖层
│   ├── status_indicator.py      # 状态指示组件
│   └── control_button.py        # 控制按钮组件
├── styles/
│   └── light_control.qss        # 样式表
└── utils/
    └── animation_helper.py      # 动画辅助工具
```

### 类设计

```mermaid
classDiagram
    class LightControlWindow {
        -QWidget central_panel
        -GlowOverlay glow_overlay
        -StatusIndicator status_indicator
        -ControlButton turn_on_button
        -ControlButton turn_off_button
        -bool is_light_on
        +__init__()
        +setup_ui()
        +setup_connections()
        +keyPressEvent(event)
        +on_turn_on_clicked()
        +on_turn_off_clicked()
        +update_ui_state()
        +toggle_fullscreen()
    }
    
    class GlowOverlay {
        -QGraphicsDropShadowEffect glow_effect
        -QPropertyAnimation animation
        -int glow_width
        +__init__(parent)
        +start_glow_animation()
        +stop_glow_animation()
        +set_glow_width(width)
        +paintEvent(event)
    }
    
    class StatusIndicator {
        -QLabel icon_label
        -QLabel text_label
        -bool is_on
        +__init__()
        +set_state(is_on: bool)
        +update_appearance()
    }
    
    class ControlButton {
        -QPushButton button
        -str button_type
        +__init__(text: str, button_type: str)
        +set_enabled(enabled: bool)
        +apply_style()
    }
    
    LightControlWindow --> GlowOverlay
    LightControlWindow --> StatusIndicator
    LightControlWindow --> ControlButton
```

### 关键实现：光晕效果

```python
class GlowOverlay(QWidget):
    """金色光晕覆盖层 - 在窗口边缘绘制渐变光晕"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.glow_width = 0
        self.max_glow_width = 80
        self.animation = QPropertyAnimation(self, b"glow_width")
        self.animation.setDuration(800)  # 800ms 动画
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
    
    def start_glow_animation(self):
        """开灯时启动光晕动画"""
        self.animation.setStartValue(0)
        self.animation.setEndValue(self.max_glow_width)
        self.animation.start()
    
    def stop_glow_animation(self):
        """关灯时关闭光晕"""
        self.animation.setStartValue(self.glow_width)
        self.animation.setEndValue(0)
        self.animation.start()
    
    def paintEvent(self, event):
        """绘制边缘光晕"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        if self.glow_width > 0:
            # 创建径向渐变
            rect = self.rect()
            gradient = QRadialGradient(rect.center(), max(rect.width(), rect.height()) / 2)
            gradient.setColorAt(0.7, QColor(255, 215, 0, 0))  # 中心透明
            gradient.setColorAt(0.9, QColor(255, 215, 0, 100))  # 中间金色
            gradient.setColorAt(1.0, QColor(255, 215, 0, 200))  # 边缘最亮
            
            painter.fillRect(rect, gradient)
```

---

## 样式表 (QSS)

```css
/* 主窗口背景 */
QMainWindow, QWidget#centralWidget {
    background-color: #1A1A1A;
}

/* 中央控制面板 */
QWidget#controlPanel {
    background-color: rgba(30, 30, 30, 0.8);
    border-radius: 16px;
}

/* 标题标签 */
QLabel#titleLabel {
    font-size: 24px;
    font-weight: bold;
    color: #FFFFFF;
}

/* 状态文字 - 关闭 */
QLabel#statusText[state="off"] {
    font-size: 16px;
    color: #888888;
}

/* 状态文字 - 开启 */
QLabel#statusText[state="on"] {
    font-size: 16px;
    color: #FFD700;
}

/* 开灯按钮 - 启用状态 */
QPushButton#turnOnButton:enabled {
    background-color: rgba(255, 215, 0, 0.2);
    color: #FFD700;
    border: 2px solid #FFD700;
    border-radius: 25px;
    font-size: 16px;
    font-weight: bold;
    padding: 10px 30px;
}

QPushButton#turnOnButton:enabled:hover {
    background-color: rgba(255, 215, 0, 0.4);
}

QPushButton#turnOnButton:enabled:pressed {
    background-color: rgba(255, 215, 0, 0.6);
}

/* 开灯按钮 - 禁用状态 */
QPushButton#turnOnButton:disabled {
    background-color: rgba(60, 60, 60, 0.5);
    color: #666666;
    border: 2px solid #444444;
    border-radius: 25px;
    font-size: 16px;
    padding: 10px 30px;
}

/* 关灯按钮 - 启用状态 */
QPushButton#turnOffButton:enabled {
    background-color: rgba(100, 100, 100, 0.3);
    color: #AAAAAA;
    border: 2px solid #666666;
    border-radius: 25px;
    font-size: 16px;
    font-weight: bold;
    padding: 10px 30px;
}

QPushButton#turnOffButton:enabled:hover {
    background-color: rgba(150, 150, 150, 0.4);
}

QPushButton#turnOffButton:enabled:pressed {
    background-color: rgba(200, 200, 200, 0.5);
}

/* 关灯按钮 - 禁用状态 */
QPushButton#turnOffButton:disabled {
    background-color: rgba(60, 60, 60, 0.5);
    color: #666666;
    border: 2px solid #444444;
    border-radius: 25px;
    font-size: 16px;
    padding: 10px 30px;
}
```

---

## 动画时序

```mermaid
gantt
    title 开灯动画时序
    dateFormat X
    axisFormat %L ms
    
    section 用户操作
    点击开灯按钮           :0, 50
    
    section 按钮状态
    开灯按钮禁用           :50, 100
    
    section 光晕动画
    光晕从0px开始扩展      :100, 200
    光晕扩展至40px         :200, 500
    光晕扩展至80px         :500, 900
    
    section 状态指示
    图标变为金色           :500, 600
    文字变为开启           :600, 700
```

---

## 实现要点

### 1. 全屏模式

```python
def __init__(self):
    super().__init__()
    self.showFullScreen()  # 启动时全屏
    
def keyPressEvent(self, event):
    if event.key() == Qt.Key.Key_Escape:
        self.showNormal()  # ESC 退出全屏
    elif event.key() == Qt.Key.Key_F11:
        self.toggle_fullscreen()

def toggle_fullscreen(self):
    if self.isFullScreen():
        self.showNormal()
    else:
        self.showFullScreen()
```

### 2. 光晕绘制

使用 `QPainter` 和 `QRadialGradient` 在窗口边缘绘制径向渐变光晕，通过 `QPropertyAnimation` 实现平滑的展开/收起动画。

### 3. 状态同步

```python
def update_ui_state(self):
    if self.is_light_on:
        self.turn_on_button.setEnabled(False)
        self.turn_off_button.setEnabled(True)
        self.status_indicator.set_state(True)
        self.glow_overlay.start_glow_animation()
    else:
        self.turn_on_button.setEnabled(True)
        self.turn_off_button.setEnabled(False)
        self.status_indicator.set_state(False)
        self.glow_overlay.stop_glow_animation()
```

---

## 扩展预留

1. **通信接口**：按钮点击处理函数中预留通信调用位置
2. **光晕颜色**：可扩展为可配置的颜色主题
3. **动画速度**：可配置光晕动画持续时间
4. **快捷键**：预留快捷键支持（如空格键切换灯光）

---

## 待确认事项

- [ ] 光晕最大宽度 80px 是否合适？
- [ ] 动画时长 800ms 是否满意？
- [ ] 是否需要添加光晕的"呼吸"效果（开灯后持续微微闪烁）？
- [ ] 是否需要窗口图标？
