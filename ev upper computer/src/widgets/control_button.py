"""
控制按钮组件
用于控制灯光开关的按钮
"""

from PySide6.QtWidgets import QPushButton, QGraphicsDropShadowEffect
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, Property, QSize
from PySide6.QtGui import QColor


class ControlButton(QPushButton):
    """
    控制按钮组件
    
    用于灯光控制的按钮，支持两种类型：
    - 'on': 开灯按钮（金色主题）
    - 'off': 关灯按钮（灰色主题）
    
    支持悬停和按下状态的视觉反馈。
    """
    
    # 按钮尺寸
    BUTTON_WIDTH = 140
    BUTTON_HEIGHT = 50
    
    # 颜色方案
    STYLES = {
        'on': {
            'enabled': {
                'background': 'rgba(255, 215, 0, 0.2)',
                'hover': 'rgba(255, 215, 0, 0.4)',
                'pressed': 'rgba(255, 215, 0, 0.6)',
                'color': '#FFD700',
                'border': '2px solid #FFD700',
            },
            'disabled': {
                'background': 'rgba(60, 60, 60, 0.5)',
                'color': '#666666',
                'border': '2px solid #444444',
            }
        },
        'off': {
            'enabled': {
                'background': 'rgba(100, 100, 100, 0.3)',
                'hover': 'rgba(150, 150, 150, 0.4)',
                'pressed': 'rgba(200, 200, 200, 0.5)',
                'color': '#AAAAAA',
                'border': '2px solid #666666',
            },
            'disabled': {
                'background': 'rgba(60, 60, 60, 0.5)',
                'color': '#666666',
                'border': '2px solid #444444',
            }
        }
    }
    
    def __init__(self, text: str, button_type: str, parent=None):
        """
        初始化控制按钮
        
        Args:
            text: 按钮文字
            button_type: 按钮类型 ('on' 或 'off')
            parent: 父组件
        """
        super().__init__(text, parent)
        
        self._button_type = button_type
        self._hover = False
        self._pressed = False
        
        # 设置按钮属性
        self.setFixedSize(QSize(self.BUTTON_WIDTH, self.BUTTON_HEIGHT))
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        # 应用初始样式
        self._apply_style()
        
        # 添加阴影效果
        self._setup_shadow()
    
    def _setup_shadow(self):
        """设置阴影效果"""
        self._shadow = QGraphicsDropShadowEffect(self)
        self._shadow.setBlurRadius(15)
        self._shadow.setOffset(0, 2)
        self._shadow.setColor(QColor(0, 0, 0, 80))
        self.setGraphicsEffect(self._shadow)
    
    def _apply_style(self):
        """应用样式"""
        style = self.STYLES.get(self._button_type, self.STYLES['off'])
        
        if self.isEnabled():
            # 根据悬停/按下状态选择样式
            if self._pressed:
                bg = style['enabled']['pressed']
            elif self._hover:
                bg = style['enabled']['hover']
            else:
                bg = style['enabled']['background']
            
            color = style['enabled']['color']
            border = style['enabled']['border']
        else:
            bg = style['disabled']['background']
            color = style['disabled']['color']
            border = style['disabled']['border']
        
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg};
                color: {color};
                border: {border};
                border-radius: 25px;
                font-size: 16px;
                font-weight: bold;
                padding: 10px 30px;
            }}
        """)
    
    def enterEvent(self, event):
        """鼠标进入事件"""
        self._hover = True
        self._apply_style()
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """鼠标离开事件"""
        self._hover = False
        self._pressed = False
        self._apply_style()
        super().leaveEvent(event)
    
    def mousePressEvent(self, event):
        """鼠标按下事件"""
        if event.button() == Qt.MouseButton.LeftButton:
            self._pressed = True
            self._apply_style()
        super().mousePressEvent(event)
    
    def mouseReleaseEvent(self, event):
        """鼠标释放事件"""
        self._pressed = False
        self._apply_style()
        super().mouseReleaseEvent(event)
    
    def setEnabled(self, enabled: bool):
        """设置按钮启用状态"""
        super().setEnabled(enabled)
        self._apply_style()
        
        # 更新阴影效果
        if enabled:
            self._shadow.setColor(QColor(0, 0, 0, 80))
        else:
            self._shadow.setColor(QColor(0, 0, 0, 0))
    
    def set_button_type(self, button_type: str):
        """
        设置按钮类型
        
        Args:
            button_type: 'on' 或 'off'
        """
        self._button_type = button_type
        self._apply_style()
