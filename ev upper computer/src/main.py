"""
灯光控制程序入口

运行此文件启动灯光控制界面。

快捷键:
- ESC: 退出全屏
- F11: 切换全屏/窗口模式
- 空格: 切换灯光状态
"""

import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from ui.light_control_window import LightControlWindow


def main():
    """程序主入口"""
    # 创建应用
    app = QApplication(sys.argv)
    
    # 设置应用属性
    app.setApplicationName("灯光控制")
    app.setApplicationVersion("1.0.0")
    
    # 高DPI支持在 PySide6 6.x 中默认启用，无需手动设置
    
    # 创建主窗口
    window = LightControlWindow()
    
    # 显示窗口（全屏）
    window.show()
    
    # 运行应用
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
