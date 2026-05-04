"""
串口配置对话框

用于选择和连接串口的对话框界面。
"""

from typing import Optional

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QComboBox, QPushButton, QFrame, QMessageBox
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor

from core.serial_manager import SerialManager


class SerialConfigDialog(QDialog):
    """
    串口配置对话框
    
    提供串口选择和连接功能：
    - 显示可用串口列表
    - 连接/断开串口
    - 显示连接状态
    
    Signals:
        connection_changed: 连接状态改变时发出，参数为是否已连接
    """
    
    # 对话框尺寸
    DIALOG_WIDTH = 320
    DIALOG_HEIGHT = 200
    
    def __init__(self, serial_manager: SerialManager, parent=None):
        """
        初始化串口配置对话框
        
        Args:
            serial_manager: 串口管理器实例
            parent: 父窗口
        """
        super().__init__(parent)
        
        self._serial_manager = serial_manager
        
        # 设置对话框属性
        self._setup_dialog()
        
        # 设置UI
        self._setup_ui()
        
        # 连接信号
        self._setup_connections()
        
        # 刷新串口列表
        self._refresh_ports()
        
        # 更新UI状态
        self._update_ui_state()
    
    def _setup_dialog(self):
        """设置对话框属性"""
        self.setWindowTitle("串口配置")
        self.setFixedSize(self.DIALOG_WIDTH, self.DIALOG_HEIGHT)
        self.setWindowFlags(
            Qt.WindowType.Dialog | 
            Qt.WindowType.WindowTitleHint | 
            Qt.WindowType.WindowCloseButtonHint
        )
        
        # 设置样式
        self.setStyleSheet("""
            QDialog {
                background-color: #2A2A2A;
            }
            QLabel {
                color: #FFFFFF;
                font-size: 14px;
            }
            QComboBox {
                background-color: #3A3A3A;
                color: #FFFFFF;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 6px 10px;
                font-size: 14px;
                min-width: 150px;
            }
            QComboBox:hover {
                border-color: #FFD700;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid #AAAAAA;
                margin-right: 5px;
            }
            QComboBox QAbstractItemView {
                background-color: #3A3A3A;
                color: #FFFFFF;
                selection-background-color: #FFD700;
                selection-color: #000000;
                border: 1px solid #555555;
            }
            QPushButton {
                background-color: #3A3A3A;
                color: #FFFFFF;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 14px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #4A4A4A;
                border-color: #FFD700;
            }
            QPushButton:pressed {
                background-color: #5A5A5A;
            }
            QPushButton:disabled {
                background-color: #2A2A2A;
                color: #666666;
                border-color: #333333;
            }
        """)
    
    def _setup_ui(self):
        """设置UI布局"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 标题
        title_label = QLabel("串口配置")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #FFD700;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        # 串口选择区域
        port_layout = QHBoxLayout()
        port_layout.setSpacing(10)
        
        port_label = QLabel("串口:")
        port_label.setFixedWidth(50)
        port_layout.addWidget(port_label)
        
        self.port_combo = QComboBox()
        self.port_combo.setPlaceholderText("选择串口...")
        port_layout.addWidget(self.port_combo, 1)
        
        # 刷新按钮
        self.refresh_btn = QPushButton("🔄")
        self.refresh_btn.setFixedSize(36, 36)
        self.refresh_btn.setToolTip("刷新串口列表")
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                font-size: 16px;
                padding: 0;
                min-width: 36px;
                max-width: 36px;
            }
        """)
        port_layout.addWidget(self.refresh_btn)
        
        layout.addLayout(port_layout)
        
        # 状态显示
        status_layout = QHBoxLayout()
        status_layout.setSpacing(10)
        
        status_label = QLabel("状态:")
        status_label.setFixedWidth(50)
        status_layout.addWidget(status_label)
        
        # 状态指示器
        self.status_indicator = QLabel("●")
        self.status_indicator.setStyleSheet("font-size: 16px; color: #666666;")
        status_layout.addWidget(self.status_indicator)
        
        self.status_text = QLabel("未连接")
        self.status_text.setStyleSheet("color: #888888;")
        status_layout.addWidget(self.status_text, 1)
        
        layout.addLayout(status_layout)
        
        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("background-color: #444444;")
        line.setFixedHeight(1)
        layout.addWidget(line)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        # 连接/断开按钮
        self.connect_btn = QPushButton("连接")
        self.connect_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 215, 0, 0.2);
                color: #FFD700;
                border: 1px solid #FFD700;
            }
            QPushButton:hover {
                background-color: rgba(255, 215, 0, 0.4);
            }
            QPushButton:disabled {
                background-color: rgba(60, 60, 60, 0.5);
                color: #666666;
                border-color: #444444;
            }
        """)
        button_layout.addWidget(self.connect_btn)
        
        # 取消按钮
        self.cancel_btn = QPushButton("关闭")
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
    
    def _setup_connections(self):
        """连接信号和槽"""
        # 按钮信号
        self.connect_btn.clicked.connect(self._on_connect_clicked)
        self.cancel_btn.clicked.connect(self.reject)
        self.refresh_btn.clicked.connect(self._refresh_ports)
        
        # 串口管理器信号
        self._serial_manager.connected.connect(self._on_connected)
        self._serial_manager.disconnected.connect(self._on_disconnected)
        self._serial_manager.error_occurred.connect(self._on_error)
    
    def _refresh_ports(self):
        """刷新串口列表"""
        current_port = self.port_combo.currentData()
        
        self.port_combo.clear()
        
        ports = SerialManager.get_available_ports()
        
        if not ports:
            self.port_combo.setPlaceholderText("未检测到串口")
            return
        
        for port_info in ports:
            # 显示格式: COM3 - CH340 (USB-SERIAL)
            display_text = f"{port_info['port_name']}"
            if port_info['description']:
                display_text += f" - {port_info['description']}"
            
            self.port_combo.addItem(display_text, port_info['port_name'])
        
        # 尝试恢复之前选择的串口
        if current_port:
            index = self.port_combo.findData(current_port)
            if index >= 0:
                self.port_combo.setCurrentIndex(index)
    
    def _update_ui_state(self):
        """更新UI状态"""
        is_connected = self._serial_manager.is_connected
        
        if is_connected:
            # 已连接状态
            self.status_indicator.setStyleSheet("font-size: 16px; color: #00FF00;")
            self.status_text.setText(f"已连接 ({self._serial_manager.current_port_name})")
            self.status_text.setStyleSheet("color: #00FF00;")
            
            self.connect_btn.setText("断开")
            self.port_combo.setEnabled(False)
            self.refresh_btn.setEnabled(False)
        else:
            # 未连接状态
            self.status_indicator.setStyleSheet("font-size: 16px; color: #666666;")
            self.status_text.setText("未连接")
            self.status_text.setStyleSheet("color: #888888;")
            
            self.connect_btn.setText("连接")
            self.port_combo.setEnabled(True)
            self.refresh_btn.setEnabled(True)
    
    def _on_connect_clicked(self):
        """连接/断开按钮点击处理"""
        if self._serial_manager.is_connected:
            # 断开连接
            self._serial_manager.disconnect()
        else:
            # 连接串口
            port_name = self.port_combo.currentData()
            if not port_name:
                QMessageBox.warning(self, "警告", "请先选择一个串口")
                return
            
            # 禁用按钮，防止重复点击
            self.connect_btn.setEnabled(False)
            
            # 尝试连接
            if not self._serial_manager.connect(port_name):
                self.connect_btn.setEnabled(True)
    
    def _on_connected(self):
        """串口连接成功处理"""
        self._update_ui_state()
        self.connect_btn.setEnabled(True)
    
    def _on_disconnected(self):
        """串口断开处理"""
        self._update_ui_state()
    
    def _on_error(self, error_msg: str):
        """错误处理"""
        QMessageBox.critical(self, "错误", error_msg)
    
    def reject(self):
        """重写关闭事件"""
        # 直接关闭对话框，不执行其他操作
        super().reject()
