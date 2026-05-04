"""
灯光控制主窗口
全屏显示，包含状态指示和控制按钮
"""

from typing import Optional

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QMessageBox, QSlider
)
from PySide6.QtCore import Qt, QSize, QTimer
from PySide6.QtGui import QColor, QKeyEvent

from widgets.glow_overlay import GlowOverlay
from widgets.status_indicator import StatusIndicator
from widgets.control_button import ControlButton
from widgets.connection_status import ConnectionStatus
from core.serial_manager import SerialManager
from ui.serial_config_dialog import SerialConfigDialog


class LightControlWindow(QMainWindow):
    """
    灯光控制主窗口
    
    全屏显示的灯光控制界面，包含：
    - 金色边缘光晕效果
    - 状态指示灯
    - 开灯/关灯按钮
    - 串口连接状态
    """
    
    # 控制面板尺寸
    PANEL_WIDTH = 360
    PANEL_HEIGHT = 420
    
    def __init__(self):
        super().__init__()
        
        # 灯光状态
        self._is_light_on = False

        # GPIO 状态：None 表示未检测
        self._gpio_state: Optional[bool] = None

        # 亮度发送节流：保存待发送的亮度
        self._pending_brightness: Optional[float] = None
        self._brightness_timer = QTimer(self)
        self._brightness_timer.setInterval(20)
        self._brightness_timer.setSingleShot(True)
        self._brightness_timer.timeout.connect(self._send_pending_brightness)
        
        # 串口管理器
        self._serial_manager = SerialManager(self)
        
        # 设置窗口属性
        self._setup_window()
        
        # 设置UI
        self._setup_ui()
        
        # 连接信号
        self._setup_connections()
        
        # 初始化UI状态
        self._update_ui_state()
        self._update_gpio_ui(None)
        self._set_connection_controls_enabled(False)
    
    def _setup_window(self):
        """设置窗口属性"""
        self.setWindowTitle("灯光控制")
        
        # 启动时全屏显示
        self.showFullScreen()
    
    def _setup_ui(self):
        """设置UI布局"""
        # 创建光晕覆盖层作为中央部件
        self.glow_overlay = GlowOverlay(self)
        self.setCentralWidget(self.glow_overlay)
        
        # 在光晕层上创建布局
        main_layout = QVBoxLayout(self.glow_overlay)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 创建控制面板
        self.control_panel = self._create_control_panel()
        main_layout.addWidget(self.control_panel, 0, Qt.AlignmentFlag.AlignCenter)
    
    def _create_control_panel(self) -> QFrame:
        """创建控制面板"""
        panel = QFrame()
        panel.setObjectName("controlPanel")
        panel.setFixedSize(QSize(self.PANEL_WIDTH, self.PANEL_HEIGHT))
        
        # 设置面板样式 - 半透明深色背景
        panel.setStyleSheet("""
            QFrame#controlPanel {
                background-color: rgba(30, 30, 30, 0.85);
                border-radius: 16px;
                border: 1px solid rgba(255, 255, 255, 0.1);
            }
        """)
        
        # 面板布局
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(30, 20, 30, 20)
        layout.setSpacing(15)
        
        # 标题栏（包含标题和设置按钮）
        title_layout = QHBoxLayout()
        title_layout.setSpacing(10)
        
        # 标题
        title_label = QLabel("💡 灯光控制")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: #FFFFFF;
            }
        """)
        title_layout.addWidget(title_label, 1)
        
        # 设置按钮
        self.settings_btn = QPushButton("⚙️")
        self.settings_btn.setFixedSize(32, 32)
        self.settings_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.settings_btn.setToolTip("串口设置")
        self.settings_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(100, 100, 100, 0.3);
                border: 1px solid rgba(255, 255, 255, 0.2);
                border-radius: 16px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: rgba(255, 215, 0, 0.3);
                border-color: #FFD700;
            }
            QPushButton:pressed {
                background-color: rgba(255, 215, 0, 0.5);
            }
        """)
        title_layout.addWidget(self.settings_btn)
        
        layout.addLayout(title_layout)
        
        # 连接状态
        self.connection_status = ConnectionStatus()
        self.connection_status.setStyleSheet("""
            ConnectionStatus {
                background-color: rgba(50, 50, 50, 0.5);
                border-radius: 4px;
            }
        """)
        layout.addWidget(self.connection_status)

        # GPIO 状态显示
        gpio_frame = QFrame()
        gpio_layout = QHBoxLayout(gpio_frame)
        gpio_layout.setContentsMargins(10, 4, 10, 4)
        gpio_layout.setSpacing(6)

        gpio_title = QLabel("GPIO PA4:")
        gpio_title.setStyleSheet("font-size: 12px; color: #CCCCCC;")
        gpio_layout.addWidget(gpio_title)

        self.gpio_indicator = QLabel("●")
        self.gpio_indicator.setStyleSheet("font-size: 12px; color: #666666;")
        gpio_layout.addWidget(self.gpio_indicator)

        self.gpio_text = QLabel("未检测")
        self.gpio_text.setStyleSheet("font-size: 12px; color: #888888;")
        gpio_layout.addWidget(self.gpio_text)

        gpio_layout.addStretch()
        layout.addWidget(gpio_frame)
        
        # 状态指示器
        self.status_indicator = StatusIndicator()
        layout.addWidget(self.status_indicator, 0, Qt.AlignmentFlag.AlignCenter)

        # 亮度控制区域
        brightness_frame = QFrame()
        brightness_layout = QHBoxLayout(brightness_frame)
        brightness_layout.setContentsMargins(10, 0, 10, 0)
        brightness_layout.setSpacing(8)

        brightness_label = QLabel("亮度:")
        brightness_label.setStyleSheet("font-size: 12px; color: #CCCCCC;")
        brightness_layout.addWidget(brightness_label)

        self.brightness_slider = QSlider(Qt.Orientation.Horizontal)
        self.brightness_slider.setRange(0, 1000)
        self.brightness_slider.setValue(0)
        self.brightness_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                height: 6px;
                background: #444444;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                width: 14px;
                background: #FFD700;
                border-radius: 7px;
                margin: -4px 0;
            }
            QSlider::sub-page:horizontal {
                background: #FFD700;
                border-radius: 3px;
            }
        """)
        brightness_layout.addWidget(self.brightness_slider, 1)

        self.brightness_value = QLabel("0.000")
        self.brightness_value.setStyleSheet("font-size: 12px; color: #FFD700;")
        brightness_layout.addWidget(self.brightness_value)

        layout.addWidget(brightness_frame)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        button_layout.setSpacing(20)
        
        # 开灯按钮
        self.turn_on_button = ControlButton("开灯", "on")
        button_layout.addWidget(self.turn_on_button)
        
        # 关灯按钮
        self.turn_off_button = ControlButton("关灯", "off")
        button_layout.addWidget(self.turn_off_button)
        
        layout.addLayout(button_layout)

        # 反转按钮（独立一行，避免拥挤）
        toggle_layout = QHBoxLayout()
        toggle_layout.setSpacing(10)

        self.toggle_button = QPushButton("反转")
        self.toggle_button.setFixedHeight(36)
        self.toggle_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle_button.setStyleSheet("""
            QPushButton {
                background-color: rgba(100, 100, 100, 0.3);
                color: #FFFFFF;
                border: 1px solid rgba(255, 255, 255, 0.2);
                border-radius: 18px;
                font-size: 14px;
                padding: 6px 20px;
            }
            QPushButton:hover {
                background-color: rgba(255, 215, 0, 0.3);
                border-color: #FFD700;
            }
            QPushButton:pressed {
                background-color: rgba(255, 215, 0, 0.5);
            }
            QPushButton:disabled {
                background-color: rgba(60, 60, 60, 0.5);
                color: #666666;
                border-color: #444444;
            }
        """)
        toggle_layout.addStretch()
        toggle_layout.addWidget(self.toggle_button)
        toggle_layout.addStretch()

        layout.addLayout(toggle_layout)
        
        return panel
    
    def _setup_connections(self):
        """连接信号和槽"""
        # 按钮信号
        self.turn_on_button.clicked.connect(self._on_turn_on_clicked)
        self.turn_off_button.clicked.connect(self._on_turn_off_clicked)
        self.settings_btn.clicked.connect(self._show_serial_config_dialog)
        self.connection_status.clicked.connect(self._show_serial_config_dialog)
        
        # 串口管理器信号
        self._serial_manager.connected.connect(self._on_serial_connected)
        self._serial_manager.disconnected.connect(self._on_serial_disconnected)
        self._serial_manager.error_occurred.connect(self._on_serial_error)
        self._serial_manager.gpio_state_changed.connect(self._on_gpio_state_changed)

        # 亮度控制
        self.brightness_slider.valueChanged.connect(self._on_brightness_changed)
        self.brightness_slider.sliderReleased.connect(self._on_brightness_released)

        # 反转按钮
        self.toggle_button.clicked.connect(self._on_toggle_clicked)
    
    def _on_turn_on_clicked(self):
        """开灯按钮点击处理"""
        # 检查串口连接
        if not self._serial_manager.is_connected:
            QMessageBox.warning(
                self, 
                "警告", 
                "串口未连接，请先连接串口后再操作。\n\n点击右上角 ⚙️ 按钮进行串口设置。"
            )
            return
        
        # 发送开灯指令
        if self._serial_manager.send_light_on():
            # 更新状态
            self._is_light_on = True
            self._update_ui_state()
        else:
            QMessageBox.critical(self, "错误", "发送开灯指令失败")
    
    def _on_turn_off_clicked(self):
        """关灯按钮点击处理"""
        # 检查串口连接
        if not self._serial_manager.is_connected:
            QMessageBox.warning(
                self, 
                "警告", 
                "串口未连接，请先连接串口后再操作。\n\n点击右上角 ⚙️ 按钮进行串口设置。"
            )
            return
        
        # 发送关灯指令
        if self._serial_manager.send_light_off():
            # 更新状态
            self._is_light_on = False
            self._update_ui_state()
        else:
            QMessageBox.critical(self, "错误", "发送关灯指令失败")

    def _on_toggle_clicked(self):
        """反转按钮点击处理"""
        if not self._serial_manager.is_connected:
            QMessageBox.warning(
                self,
                "警告",
                "串口未连接，请先连接串口后再操作。\n\n点击右上角 ⚙️ 按钮进行串口设置。"
            )
            return

        if self._serial_manager.send_light_toggle():
            # 反转指令发送成功，UI 进行同步更新
            self._is_light_on = not self._is_light_on
            self._update_ui_state()
        else:
            QMessageBox.critical(self, "错误", "发送反转指令失败")

    def _on_brightness_changed(self, value: int):
        """亮度滑条变化处理（带节流）"""
        # 将 0~1000 映射为 0.0~1.0
        brightness = value / 1000.0
        self.brightness_value.setText(f"{brightness:.3f}")

        # 保存待发送值（用于节流）
        self._pending_brightness = brightness

        # 若已连接，启动单次定时器以限制发送频率（约 50Hz）
        if self._serial_manager.is_connected and not self._brightness_timer.isActive():
            self._brightness_timer.start()

    def _on_brightness_released(self):
        """滑条释放时，确保发送最终亮度"""
        self._send_pending_brightness()

    def _send_pending_brightness(self):
        """发送节流后的亮度值"""
        if self._pending_brightness is None:
            return

        if not self._serial_manager.is_connected:
            return

        # 发送当前待处理亮度
        if not self._serial_manager.send_brightness(self._pending_brightness):
            # 亮度变化频繁时避免弹窗干扰，这里仅输出日志
            print("亮度指令发送失败")
    
    def _show_serial_config_dialog(self):
        """显示串口配置对话框"""
        dialog = SerialConfigDialog(self._serial_manager, self)
        dialog.exec()
    
    def _on_serial_connected(self):
        """串口连接成功处理"""
        self.connection_status.set_connected(True, self._serial_manager.current_port_name)
        self._set_connection_controls_enabled(True)
    
    def _on_serial_disconnected(self):
        """串口断开处理"""
        self.connection_status.set_connected(False)
        self._set_connection_controls_enabled(False)
        self._update_gpio_ui(None)
    
    def _on_serial_error(self, error_msg: str):
        """串口错误处理"""
        # 错误信息已在对话框中显示，这里可以记录日志
        print(f"串口错误: {error_msg}")

    def _on_gpio_state_changed(self, is_high: bool):
        """GPIO 状态变化处理"""
        # 保存并更新 GPIO 显示
        self._gpio_state = is_high
        self._update_gpio_ui(is_high)
    
    def _update_ui_state(self):
        """根据状态更新界面"""
        if self._is_light_on:
            # 灯光开启状态
            self.turn_on_button.setEnabled(False)
            self.turn_off_button.setEnabled(True)
            self.status_indicator.set_state(True)
            self.glow_overlay.start_glow_animation()
        else:
            # 灯光关闭状态
            self.turn_on_button.setEnabled(True)
            self.turn_off_button.setEnabled(False)
            self.status_indicator.set_state(False)
            self.glow_overlay.stop_glow_animation()

    def _update_gpio_ui(self, state: Optional[bool]):
        """更新 GPIO 状态显示"""
        if state is None:
            self.gpio_indicator.setStyleSheet("font-size: 12px; color: #666666;")
            self.gpio_text.setText("未检测")
            self.gpio_text.setStyleSheet("font-size: 12px; color: #888888;")
        elif state:
            self.gpio_indicator.setStyleSheet("font-size: 12px; color: #00FF00;")
            self.gpio_text.setText("高电平")
            self.gpio_text.setStyleSheet("font-size: 12px; color: #00FF00;")
        else:
            self.gpio_indicator.setStyleSheet("font-size: 12px; color: #FF5555;")
            self.gpio_text.setText("低电平")
            self.gpio_text.setStyleSheet("font-size: 12px; color: #FF5555;")

    def _set_connection_controls_enabled(self, enabled: bool):
        """根据连接状态启用/禁用控制组件"""
        self.brightness_slider.setEnabled(enabled)
        self.toggle_button.setEnabled(enabled)
        if not enabled:
            # 断开连接时清理节流状态，避免误发送
            if self._brightness_timer.isActive():
                self._brightness_timer.stop()
            self._pending_brightness = None
    
    def keyPressEvent(self, event: QKeyEvent):
        """键盘事件处理"""
        if event.key() == Qt.Key.Key_Escape:
            # ESC 键退出全屏
            self.showNormal()
        elif event.key() == Qt.Key.Key_F11:
            # F11 键切换全屏
            self.toggle_fullscreen()
        elif event.key() == Qt.Key.Key_Space:
            # 空格键切换灯光状态
            if self._serial_manager.is_connected:
                if self._is_light_on:
                    if self._serial_manager.send_light_off():
                        self._is_light_on = False
                        self._update_ui_state()
                else:
                    if self._serial_manager.send_light_on():
                        self._is_light_on = True
                        self._update_ui_state()
            else:
                # 未连接时仅更新UI状态（用于测试）
                self._is_light_on = not self._is_light_on
                self._update_ui_state()
        else:
            super().keyPressEvent(event)
    
    def toggle_fullscreen(self):
        """切换全屏/窗口模式"""
        if self.isFullScreen():
            self.showNormal()
            # 设置一个合理的窗口大小
            self.resize(800, 600)
        else:
            self.showFullScreen()
    
    def set_light_state(self, is_on: bool):
        """
        设置灯光状态（供外部调用）
        
        Args:
            is_on: True 表示开启，False 表示关闭
        """
        self._is_light_on = is_on
        self._update_ui_state()
    
    def get_light_state(self) -> bool:
        """获取当前灯光状态"""
        return self._is_light_on
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        # 断开串口连接
        if self._serial_manager.is_connected:
            self._serial_manager.disconnect()
        super().closeEvent(event)
