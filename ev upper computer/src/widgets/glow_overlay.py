"""
金色光晕覆盖层组件
整个窗口背景泛起渐变金光效果
"""

from PySide6.QtWidgets import QWidget
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, Property, QRect, QRectF
from PySide6.QtGui import QPainter, QColor, QLinearGradient, QRadialGradient, QPen, QBrush, QPainterPath


class GlowOverlay(QWidget):
    """
    金色光晕覆盖层
    
    整个窗口背景泛起渐变金光，
    支持动画展开/收起效果。
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 设置属性
        self._glow_intensity = 0.0  # 光晕强度 (0.0 - 1.0)
        self._glow_color = QColor(255, 215, 0)  # 金色 #FFD700
        
        # 不设置 WA_TransparentForMouseEvents，否则子部件无法接收鼠标事件
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        
        # 创建动画
        self.animation = QPropertyAnimation(self, b"glow_intensity")
        self.animation.setDuration(800)  # 800ms
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        
    def get_glow_intensity(self):
        """获取光晕强度"""
        return self._glow_intensity
    
    def set_glow_intensity(self, intensity):
        """设置光晕强度"""
        if self._glow_intensity != intensity:
            self._glow_intensity = intensity
            self.update()  # 触发重绘
    
    # 定义属性供动画使用
    glow_intensity = Property(float, get_glow_intensity, set_glow_intensity)
    
    def start_glow_animation(self):
        """启动光晕展开动画（开灯）"""
        self.animation.stop()
        self.animation.setStartValue(self._glow_intensity)
        self.animation.setEndValue(1.0)
        self.animation.start()
    
    def stop_glow_animation(self):
        """启动光晕收起动画（关灯）"""
        self.animation.stop()
        self.animation.setStartValue(self._glow_intensity)
        self.animation.setEndValue(0.0)
        self.animation.start()
    
    def set_glow_color(self, color: QColor):
        """设置光晕颜色"""
        self._glow_color = color
    
    def paintEvent(self, event):
        """绘制整个背景的金色光晕"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 获取窗口尺寸
        rect = self.rect()
        width = rect.width()
        height = rect.height()
        
        # 基础背景色 - 深灰色
        base_color = QColor(26, 26, 26)  # #1A1A1A
        painter.fillRect(rect, base_color)
        
        if self._glow_intensity <= 0:
            return
        
        # 计算光晕强度
        intensity = self._glow_intensity
        
        # 方案1: 从四边向中心的渐变光晕
        # 创建一个径向渐变，从边缘向中心
        center_x = width / 2
        center_y = height / 2
        radius = max(width, height)  # 使用较大的尺寸作为半径
        
        # 径向渐变 - 边缘亮，中心暗
        radial_gradient = QRadialGradient(center_x, center_y, radius)
        
        # 边缘颜色 (金色，较亮)
        edge_alpha = int(180 * intensity)
        edge_color = QColor(255, 215, 0, edge_alpha)
        
        # 中间过渡色
        mid_alpha = int(100 * intensity)
        mid_color = QColor(255, 200, 50, mid_alpha)
        
        # 中心颜色 (较暗)
        inner_alpha = int(30 * intensity)
        inner_color = QColor(255, 180, 50, inner_alpha)
        
        # 完全透明
        transparent = QColor(255, 215, 0, 0)
        
        radial_gradient.setColorAt(0.0, inner_color)      # 中心
        radial_gradient.setColorAt(0.5, mid_color)        # 中间
        radial_gradient.setColorAt(0.8, edge_color)       # 接近边缘
        radial_gradient.setColorAt(1.0, edge_color)       # 边缘最亮
        
        # 填充整个背景
        painter.fillRect(rect, radial_gradient)
        
        # 方案2: 额外添加四边的线性渐变增强边缘效果
        glow_width = int(min(width, height) * 0.15 * intensity)  # 光晕宽度为窗口尺寸的15%
        
        if glow_width > 0:
            # 顶部光晕
            top_gradient = QLinearGradient(0, 0, 0, glow_width)
            self._setup_edge_gradient(top_gradient, intensity)
            painter.fillRect(QRect(0, 0, width, glow_width), top_gradient)
            
            # 底部光晕
            bottom_gradient = QLinearGradient(0, height, 0, height - glow_width)
            self._setup_edge_gradient(bottom_gradient, intensity)
            painter.fillRect(QRect(0, height - glow_width, width, glow_width), bottom_gradient)
            
            # 左侧光晕
            left_gradient = QLinearGradient(0, 0, glow_width, 0)
            self._setup_edge_gradient(left_gradient, intensity)
            painter.fillRect(QRect(0, 0, glow_width, height), left_gradient)
            
            # 右侧光晕
            right_gradient = QLinearGradient(width, 0, width - glow_width, 0)
            self._setup_edge_gradient(right_gradient, intensity)
            painter.fillRect(QRect(width - glow_width, 0, glow_width, height), right_gradient)
        
        # 绘制边缘发光线条
        self._draw_edge_lines(painter, rect, intensity)
    
    def _setup_edge_gradient(self, gradient: QLinearGradient, intensity: float):
        """设置边缘渐变颜色"""
        alpha = int(200 * intensity)
        
        # 边缘颜色 (最亮)
        edge_color = QColor(255, 215, 0, alpha)
        # 中间颜色
        mid_color = QColor(255, 200, 50, int(alpha * 0.5))
        # 内部颜色 (较淡)
        inner_color = QColor(255, 180, 50, int(alpha * 0.1))
        # 完全透明
        transparent = QColor(255, 215, 0, 0)
        
        gradient.setColorAt(0.0, edge_color)
        gradient.setColorAt(0.3, mid_color)
        gradient.setColorAt(0.7, inner_color)
        gradient.setColorAt(1.0, transparent)
    
    def _draw_edge_lines(self, painter: QPainter, rect: QRect, intensity: float):
        """绘制边缘发光线条"""
        alpha = int(255 * intensity)
        
        # 外层线条 - 更亮
        pen = QPen(QColor(255, 215, 0, alpha))
        pen.setWidth(4)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(rect.adjusted(2, 2, -2, -2))
        
        # 内层线条 - 稍暗
        pen2 = QPen(QColor(255, 230, 100, int(alpha * 0.7)))
        pen2.setWidth(2)
        painter.setPen(pen2)
        painter.drawRect(rect.adjusted(6, 6, -6, -6))
        
    def resizeEvent(self, event):
        """窗口大小改变时调整自身大小"""
        super().resizeEvent(event)
        # 作为中央部件，会自动调整大小
