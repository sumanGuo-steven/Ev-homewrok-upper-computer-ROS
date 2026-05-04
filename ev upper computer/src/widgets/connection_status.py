"""
连接状态组件

显示串口连接状态的指示器组件。
"""

from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel
from PySide6.QtCore import Qt, Signal


class ConnectionStatus(QWidget):
    """
    连接状态组件
    
    显示串口连接状态，点击可打开配置对话框。
    
    Signals:
        clicked: 点击时发出
    """
    
    # 固定高度
    FIXED_HEIGHT = 28
    
    def __init__(self, parent=None):
        """
        初始化连接状态组件
        
        Args:
            parent: 父组件
        """
        super().__init__(parent)
        
        # 设置固定高度
        self.setFixedHeight(self.FIXED_HEIGHT)
        
        # 设置可点击
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        # 设置UI
        self._setup_ui()
        
        # 初始状态为未连接
        self.set_connected(False)
    
    def _setup_ui(self):
        """设置UI布局"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 4, 10, 4)
        layout.setSpacing(6)
        
        # 状态指示点
        self.indicator = QLabel("●")
        self.indicator.setStyleSheet("font-size: 12px;")
        layout.addWidget(self.indicator)
        
        # 状态文字
        self.status_text = QLabel("未连接")
        self.status_text.setStyleSheet("font-size: 12px;")
        layout.addWidget(self.status_text)
        
        layout.addStretch()
    
    def set_connected(self, is_connected: bool, port_name: str = ""):
        """
        设置连接状态
        
        Args:
            is_connected: 是否已连接
            port_name: 串口名（已连接时显示）
        """
        if is_connected:
            # 已连接状态 - 绿色
            self.indicator.setStyleSheet("font-size: 12px; color: #00FF00;")
            if port_name:
                self.status_text.setText(f"已连接 ({port_name})")
            else:
                self.status_text.setText("已连接")
            self.status_text.setStyleSheet("font-size: 12px; color: #00FF00;")
        else:
            # 未连接状态 - 灰色
            self.indicator.setStyleSheet("font-size: 12px; color: #666666;")
            self.status_text.setText("未连接")
            self.status_text.setStyleSheet("font-size: 12px; color: #888888;")
    
    def mousePressEvent(self, event):
        """鼠标点击事件"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)


# 添加 clicked 信号到类定义
ConnectionStatus.clicked = Signal()
