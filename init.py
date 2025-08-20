import sys
import time
import urllib.request
import main
from PySide6.QtWidgets import QApplication, QDialog, QLabel, QVBoxLayout, QPushButton
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QIcon

def check_network_connection():
    """检查网络连接状态"""
    try:
        urllib.request.urlopen('https://cdn.jsdelivr.net', timeout=3)
        return True
    except Exception:
        return False

def initialize():
    app = QApplication(sys.argv)
    
    # 创建启动对话框
    splash = QDialog()
    splash.setWindowFlags(
        Qt.WindowType.WindowStaysOnTopHint
    )
    splash.setFixedSize(400, 200)
    splash.setWindowTitle("应用程序启动中")
    
    # 创建布局
    layout = QVBoxLayout(splash)
    layout.setContentsMargins(20, 20, 20, 20)
    layout.setSpacing(15)
    
    # 添加标题
    title_label = QLabel("Math Solver with Sympy and LaTeX Editor")
    title_label.setFont(QFont("Arial", 12, QFont.Bold))
    title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(title_label)
    
    # 添加状态标签
    status_label = QLabel("正在检测网络连接...")
    status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(status_label)
    
    # 显示对话框
    splash.show()
    app.processEvents()
    
    # 执行网络检测
    if not check_network_connection():
        # 关闭启动对话框
        splash.close()
        
        # 创建网络错误对话框
        network_error_dialog = QDialog()
        network_error_dialog.setWindowTitle('网络错误')
        network_error_dialog.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.WindowCloseButtonHint
        )
        network_error_dialog.setFixedSize(400, 200)
        
        # 创建错误对话框布局
        error_layout = QVBoxLayout(network_error_dialog)
        error_layout.setContentsMargins(20, 20, 20, 20)
        error_layout.setSpacing(15)
        
        # 添加错误图标和消息
        error_label = QLabel("网络连接失败")
        error_label.setFont(QFont("Arial", 14, QFont.Bold))
        error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        error_layout.addWidget(error_label)
        
        # 添加详细错误信息
        detail_label = QLabel("您的网络可能无法访问本程序的服务\n请检查以下问题：")
        detail_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        error_layout.addWidget(detail_label)
        
        # 添加问题列表
        issues_label = QLabel(
            "• 网络连接是否正常\n"
            "• 防火墙是否阻止了程序访问网络\n"
            "• 代理设置是否正确\n"
            "• DNS解析是否正常"
        )
        issues_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        error_layout.addWidget(issues_label)
        
        # 添加退出按钮
        exit_button = QPushButton("退出程序")
        exit_button.clicked.connect(sys.exit)
        error_layout.addWidget(exit_button)
        
        # 显示错误对话框
        network_error_dialog.exec()
        
        # 退出程序
        sys.exit(1)
    
    # 如果网络检测通过，继续初始化
    status_label.setText("网络连接正常，正在初始化应用程序...")
    app.processEvents()
    
    
    # 创建主窗口
    app.setWindowIcon(QIcon("1.ico"))  # 设置应用程序图标
    app.setApplicationName("Math Solver with Sympy and LaTeX Editor")
    app.setApplicationVersion("1.0.0")
    window = main.LatexEditorWindow()
    main.apply_stylesheet(app, theme='light_blue.xml')  # 应用白色主题
    
    # 显示主窗口并关闭启动对话框
    window.show()
    splash.close()
    
    return app.exec()

if __name__ == "__main__":
    sys.exit(initialize())