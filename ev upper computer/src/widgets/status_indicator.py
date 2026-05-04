"""
状态指示组件
显示灯光当前状态（开启/关闭）
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, Property, QSize
from PySide6.QtGui import QColor, QPainter, QRadialGradient, QPen, QBrush


class StatusIndicator(QWidget):
    """
    状态指示组件
    
    显示一个圆形指示灯和状态文字，
    支持开启（金色发光）和关闭（灰色）两种状态。
    """
    
    # 指示灯尺寸
    INDICATOR_SIZE = 48
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 状态
        self._is_on = False
        self._glow_intensity = 0.0  # 发光强度 (0.0 - 1.0)
        
        # 颜色定义
        self._off_color = QColor(80, 80, 80)  # 关闭时灰色
        self._on_color = QColor(255, 215, 0)  # 开启时金色
        
        # 设置UI
        self._setup_ui()
        
        # 发光动画
        self._glow_animation = QPropertyAnimation(self, b"glow_intensity")
        self._glow_animation.setDuration(400)
        self._glow_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
    
    def _setup_ui(self):
        """设置UI布局"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 状态文字
        self.status_label = QLabel("灯光已关闭")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                color: #888888;
            }
        """)
        
        layout.addWidget(self.status_label)
        
        # 设置固定大小
        self.setMinimumSize(QSize(200, 80))
    
    def get_glow_intensity(self):
        """获取发光强度"""
        return self._glow_intensity
    
    def set_glow_intensity(self, intensity):
        """设置发光强度"""
        self._glow_intensity = intensity
        self.update()
    
    # 定义属性供动画使用
    glow_intensity = Property(float, get_glow_intensity, set_glow_intensity)
    
    def set_state(self, is_on: bool):
        """
        设置指示灯状态
        
        Args:
            is_on: True 表示开启，False 表示关闭
        """
        self._is_on = is_on
        
        # 更新状态文字
        if is_on:
            self.status_label.setText("灯光已开启")
            self.status_label.setStyleSheet("""
                QLabel {
                    font-size: 16px;
                    color: #FFD700;
                }
            """)
            # 启动发光动画
            self._glow_animation.stop()
            self._glow_animation.setStartValue(self._glow_intensity)
            self._glow_animation.setEndValue(1.0)
            self._glow_animation.start()
        else:
            self.status_label.setText("灯光已关闭")
            self.status_label.setStyleSheet("""
                QLabel {
                    font-size: 16px;
                    color: #888888;
                }
            """)
            # 关闭发光动画
            self._glow_animation.stop()
            self._glow_animation.setStartValue(self._glow_intensity)
            self._glow_animation.setEndValue(0.0)
            self._glow_animation.start()
    
    def is_on(self) -> bool:
        """获取当前状态"""
        return self._is_on
    
    def paintEvent(self, event):
        """绘制指示灯"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 计算指示灯位置（居中，在文字上方）
        indicator_x = (self.width() - self.INDICATOR_SIZE) // 2
        indicator_y = 5  # 顶部留一点间距
        
        # 绘制发光效果（开启状态）
        if self._glow_intensity > 0:
            glow_radius = self.INDICATOR_SIZE * (1 + 0.5 * self._glow_intensity)
            glow_gradient = QRadialGradient(
                indicator_x + self.INDICATOR_SIZE / 2,
                indicator_y + self.INDICATOR_SIZE / 2,
                glow_radius
            )
            glow_color = QColor(255, 215, 0)
            glow_color.setAlpha(int(100 * self._glow_intensity))
            glow_gradient.setColorAt(0, glow_color)
            glow_color.setAlpha(0)
            glow_gradient.setColorAt(1, glow_color)
            
            painter.setBrush(QBrush(glow_gradient))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(
                int(indicator_x + self.INDICATOR_SIZE / 2 - glow_radius),
                int(indicator_y + self.INDICATOR_SIZE / 2 - glow_radius),
                int(glow_radius * 2),
                int(glow_radius * 2)
            )
        
        # 绘制指示灯主体
        # 计算当前颜色（插值）
        current_color = QColor(
            int(self._off_color.red() + (self._on_color.red() - self._off_color.red()) * self._glow_intensity),
            int(self._off_color.green() + (self._on_color.green() - self._off_color.green()) * self._glow_intensity),
            int(self._off_color.blue() + (self._on_color.blue() - self._off_color.blue()) * self._glow_intensity)
        )
        
        # 绘制外圈
        painter.setPen(QPen(QColor(60, 60, 60), 2))
        painter.setBrush(QBrush(current_color))
        painter.drawEllipse(indicator_x, indicator_y, self.INDICATOR_SIZE, self.INDICATOR_SIZE)
        
        # 绘制高光（开启状态）
        if self._glow_intensity > 0:
            highlight_gradient = QRadialGradient(
                indicator_x + self.INDICATOR_SIZE * 0.35,
                indicator_y + self.INDICATOR_SIZE * 0.35,
                self.INDICATOR_SIZE * 0.3
            )
            highlight_color = QColor(255, 255, 255)
            highlight_color.setAlpha(int(150 * self._glow_intensity))
            highlight_gradient.setColorAt(0, highlight_color)
            highlight_color.setAlpha(0)
            highlight_gradient.setColorAt(1, highlight_color)
            
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(highlight_gradient))
            painter.drawEllipse(
                int(indicator_x + self.INDICATOR_SIZE * 0.2),
                int(indicator_y + self.INDICATOR_SIZE * 0.2),
                int(self.INDICATOR_SIZE * 0.4),
                int(self.INDICATOR_SIZE * 0.4)
            )
    
    def sizeHint(self):
        """返回建议尺寸"""
        return QSize(200, 80)
