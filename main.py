import sys
import os
import urllib.parse
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QWidget, 
    QPushButton, QHBoxLayout, QSplitter,
    QLineEdit, QSizePolicy, QLabel, QComboBox
)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtCore import Qt, QUrl, QObject, Signal
from PySide6.QtGui import QPalette, QColor, QFont, QIcon
from PySide6.QtWebChannel import QWebChannel
from qt_material import apply_stylesheet

import calc

class Bridge(QObject):
    """用于在JavaScript和Python之间通信的桥接类"""
    latexReceived = Signal(str)
    
    def send_latex(self, latex):
        """从JavaScript接收LaTeX内容"""
        self.latexReceived.emit(latex)

class LatexEditorWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Math Solver with Sympy and LaTeX Editor")
        
        # 设置初始窗口大小
        self.resize(1200, 780)
        
        # 允许改变窗口大小
        self.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, True)
        self.setWindowFlag(Qt.WindowType.WindowMinimizeButtonHint, True)
        
        # 设置白色主题
        self.set_white_theme()
        
        # 创建桥接对象
        self.bridge = Bridge()
        self.bridge.latexReceived.connect(self.handle_latex_from_js)
        
        # 创建WebChannel
        self.web_channel = QWebChannel()
        
        # 主布局
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        # 使用水平布局
        main_layout = QHBoxLayout(main_widget)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # 使用QSplitter分割左右区域
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setChildrenCollapsible(False)
        main_layout.addWidget(self.splitter)
        
        # 左侧编辑区域
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setSpacing(0)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        # 右侧结果显示区域
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setSpacing(0)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        # 将左右部件添加到分割器
        self.splitter.addWidget(left_widget)
        self.splitter.addWidget(right_widget)
        
        # 设置分割比例 (1:1)
        self.splitter.setSizes([600, 600])
        
        # 添加渲染器选择控件
        renderer_layout = QHBoxLayout()
        renderer_layout.setSpacing(5)
        renderer_layout.setContentsMargins(5, 5, 5, 5)
        
        renderer_label = QLabel("配置选项:")
        renderer_label.setFont(QFont("Simsun", 10))
        renderer_layout.addWidget(renderer_label)
        
        self.renderer_combo = QComboBox()
        self.renderer_combo.addItem("MathLive+MathJax (默认)", 0)
        self.renderer_combo.addItem("关于本软件", 1)
        # self.renderer_combo.addItem("LatexEasy (Bug 还没修完先别用)", "latex_editor_2.html")
        self.renderer_combo.setFixedHeight(30)
        self.renderer_combo.currentIndexChanged.connect(self.switch_renderer)
        renderer_layout.addWidget(self.renderer_combo)
        
        left_layout.addLayout(renderer_layout)
        
        # 创建网页编辑器 - 在左侧
        self.webview = QWebEngineView()
        left_layout.addWidget(self.webview, 1)
        
        # 在网页下方添加按钮区域
        left_button_layout = QHBoxLayout()
        left_button_layout.setSpacing(5)
        left_button_layout.setContentsMargins(5, 5, 5, 5)
        
        btn_get_latex = QPushButton("将结果传入右侧工作区")
        btn_get_latex.setFixedHeight(30)
        btn_get_latex.clicked.connect(self.get_latex_code)
        left_button_layout.addWidget(btn_get_latex)
        
        btn_copy = QPushButton("复制到剪贴板")
        btn_copy.setFixedHeight(30)
        btn_copy.clicked.connect(self.copy_to_clipboard)
        left_button_layout.addWidget(btn_copy)
        
        # 将清空按钮移到左侧
        btn_clear = QPushButton("清空内容")
        btn_clear.setFixedHeight(30)
        btn_clear.clicked.connect(self.clear_content)
        left_button_layout.addWidget(btn_clear)
        
        left_layout.addLayout(left_button_layout)
        
        # 右侧：添加标签和文本框
        
        # 添加标签：LaTeX代码
        latex_label = QLabel("LaTeX代码")
        latex_label.setFont(QFont("Arial", 10, QFont.Bold))
        latex_label.setStyleSheet("color: #333; margin-bottom: 2px;")
        right_layout.addWidget(latex_label)
        
        # LaTeX代码显示框 - 现在可编辑
        latex_layout = QHBoxLayout()
        latex_layout.setSpacing(0)
        latex_layout.setContentsMargins(0, 0, 0, 0)
        
        self.latex_display = QLineEdit()
        self.latex_display.setReadOnly(False)  # 允许编辑
        self.latex_display.setFont(QFont("Courier New", 10))
        
        self.latex_display.setStyleSheet("background-color: white; border: 1px solid #ccc; padding: 5px;")
        self.latex_display.setFixedHeight(30)
        self.latex_display.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        latex_layout.addWidget(self.latex_display)
        
        right_layout.addLayout(latex_layout)
        
        # 添加标签：Sympy代码
        sympy_label = QLabel("Sympy代码")
        sympy_label.setFont(QFont("Arial", 10, QFont.Bold))
        sympy_label.setStyleSheet("color: #333; margin-top: 10px; margin-bottom: 2px;")
        right_layout.addWidget(sympy_label)
        
        # Sympy表达式显示框 - 现在可编辑
        self.sympy_display = QLineEdit()
        self.sympy_display.setReadOnly(False)  # 允许编辑
        self.sympy_display.setFont(QFont("Courier New", 10))
        self.sympy_display.setStyleSheet("background-color: white; border: 1px solid #ccc; padding: 5px;")
        self.sympy_display.setFixedHeight(30)
        self.sympy_display.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        right_layout.addWidget(self.sympy_display)
        
        # 添加标签：转换操作
        conversion_label = QLabel("转换操作")
        conversion_label.setFont(QFont("Arial", 10, QFont.Bold))
        conversion_label.setStyleSheet("color: #333; margin-top: 10px; margin-bottom: 2px;")
        right_layout.addWidget(conversion_label)
        
        # 添加转换按钮
        conversion_layout = QHBoxLayout()
        conversion_layout.setSpacing(5)
        conversion_layout.setContentsMargins(0, 0, 0, 0)
        
        btn_latex_to_sympy = QPushButton("LaTeX → Sympy")
        btn_latex_to_sympy.setFixedHeight(30)
        btn_latex_to_sympy.clicked.connect(self.convert_latex_to_sympy)
        conversion_layout.addWidget(btn_latex_to_sympy)
        
        btn_sympy_to_latex = QPushButton("Sympy → LaTeX")
        btn_sympy_to_latex.setFixedHeight(30)
        btn_sympy_to_latex.clicked.connect(self.convert_sympy_to_latex)
        conversion_layout.addWidget(btn_sympy_to_latex)
        
        right_layout.addLayout(conversion_layout)
        
        # 添加标签：操作区
        operation_label = QLabel("操作区")
        operation_label.setFont(QFont("Arial", 10, QFont.Bold))
        operation_label.setStyleSheet("color: #333; margin-top: 10px; margin-bottom: 2px;")
        right_layout.addWidget(operation_label)
        
        # 计算按钮
        btn_evaluate = QPushButton("计算表达式")
        btn_evaluate.setFixedHeight(30)
        btn_evaluate.clicked.connect(self.evaluate_expression)
        right_layout.addWidget(btn_evaluate)
        
        # 添加数值解标签
        numerical_label = QLabel("数值解")
        numerical_label.setFont(QFont("Arial", 10, QFont.Bold))
        numerical_label.setStyleSheet("color: #333; margin-top: 5px; margin-bottom: 2px;")
        right_layout.addWidget(numerical_label)
        
        # 数值解显示框
        self.numerical_result = QLineEdit()
        self.numerical_result.setReadOnly(True)
        self.numerical_result.setFont(QFont("Courier New", 10))
        self.numerical_result.setStyleSheet("background-color: white; border: 1px solid #ccc; padding: 5px;")
        self.numerical_result.setFixedHeight(30)
        self.numerical_result.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        right_layout.addWidget(self.numerical_result)
        
        # 添加解析解标签
        analytical_label = QLabel("解析解")
        analytical_label.setFont(QFont("Arial", 10, QFont.Bold))
        analytical_label.setStyleSheet("color: #333; margin-top: 5px; margin-bottom: 2px;")
        right_layout.addWidget(analytical_label)
        
        # 解析解显示框
        self.analytical_result = QLineEdit()
        self.analytical_result.setReadOnly(True)
        self.analytical_result.setFont(QFont("Courier New", 10))
        self.analytical_result.setStyleSheet("background-color: white; border: 1px solid #ccc; padding: 5px;")
        self.analytical_result.setFixedHeight(30)
        self.analytical_result.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.analytical_result.setFont(QFont('宋体'))
        right_layout.addWidget(self.analytical_result)
        


        
        # 添加预览区标签
        preview_label = QLabel("预览区")
        preview_label.setFont(QFont("Arial", 10, QFont.Bold))
        preview_label.setStyleSheet("color: #333; margin-top: 10px; margin-bottom: 2px;")
        right_layout.addWidget(preview_label)
        
        # 添加预览区WebView - 关键修改：扩展至整个下方
        self.preview_webview = QWebEngineView()
        # 设置大小策略为扩展（Expanding），这样它会占据剩余空间
        self.preview_webview.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        right_layout.addWidget(self.preview_webview, 1)  # 添加伸缩因子1，使其扩展
        
        # 加载默认编辑器页面
        self.load_editor()
    
    def about(self):
        if sys.platform == 'win32':
            os.system('start')
        elif sys.platform == 'darwin':
            os.system('open')
        elif sys.platform == 'linux':
            os.system('xdg-open ')

    def set_white_theme(self):
        """设置白色主题"""
        
        palette = QPalette()
        # palette.setColor(QPalette.ColorRole.Text, QColor(0, 0, 0))  # 黑色文本
        # palette.setColor(QPalette.ColorRole.Base, QColor(255, 255, 255))  # 白色背景
        palette.setColor(QPalette.ColorRole.Window, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(0, 0, 0))
        palette.setColor(QPalette.ColorRole.Base, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(240, 240, 240))
        palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.ToolTipText, QColor(0, 0, 0))
        palette.setColor(QPalette.ColorRole.Text, QColor(0, 0, 0))
        palette.setColor(QPalette.ColorRole.Button, QColor(240, 240, 240))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(0, 0, 0))
        palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.Link, QColor(0, 0, 255))
        palette.setColor(QPalette.ColorRole.Highlight, QColor(0, 120, 215))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
        self.setPalette(palette)
        
        
        # 设置应用程序样式为Fusion，保持白色主题
        # QApplication.setStyle('fusion')


    def resizeEvent(self, event):
        """窗口大小变化时保持分割器比例"""
        super().resizeEvent(event)
        # 设置分割比例为1:1
        width = self.width()
        self.splitter.setSizes([width // 2, width // 2])

    def load_editor(self):

            html_content='''
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <script src="https://unpkg.com/mathlive"></script>
                <style>
                    body {
                        margin: 10px;
                        background-color: #ffffff;
                        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    }
                    math-field {
                        font-size: 22px;
                        border: 1px solid #cccccc;
                        border-radius: 5px;
                        padding: 12px;
                        background-color: #ffffff;
                        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                        height: calc(100% - 50px);
                        transition: border-color 0.3s;
                        
                        /* 设置未选中文字颜色为黑色 */
                        color: black !important;
                        --math-field-text-color: black;
                        --math-field-placeholder-color: #888888;
                    }
                    math-field:focus {
                        border-color: #1a75ff;
                        box-shadow: 0 0 0 2px rgba(26, 118, 255, 0.3);
                        outline: none;
                    }
                    .header {
                        margin-bottom: 15px;
                    }
                    h1 {
                        color: #333333;
                        margin-bottom: 5px;
                        font-size: 24px;
                    }
                    p {
                        color: #666666;
                        margin-top: 0;
                        font-size: 16px;
                    }
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>LaTeX 公式编辑器</h1>
                    <p>在下方编辑数学公式 （可以粘贴 LaTeX 代码以显示）</p>
                </div>
                <math-field id="latexEditor" style="width: 98%; height: 85%;"></math-field>
                
                <script>
                    const editor = document.getElementById('latexEditor');
                    
                    // 设置一些默认值
                    editor.value = "";
                    
                    // 与 Python 通信的函数
                    function getLatexContent() {
                        return editor.getValue();
                    }
                    
                    // 设置编辑器内容
                    function setLatexContent(value) {
                        editor.setValue(value);
                        return true;
                    }
                    
                    // 清空编辑器内容
                    function clearEditor() {
                        editor.setValue("");
                        return true;
                    }
                    
                    // 确保文本颜色始终为黑色
                    document.addEventListener('DOMContentLoaded', function() {
                        const style = document.createElement('style');
                        style.textContent = `
                            math-field::part(content) {
                                color: black !important;
                            }
                            math-field::part(selection) {
                                background-color: rgba(0, 120, 215, 0.3);
                            }
                        `;
                        document.head.appendChild(style);
                    });
                </script>
            </body>
            </html>
                        '''
            
            # 注入JavaScript桥接代码
            js_bridge = f"""
            <script>
                // 创建与Python通信的函数
                function sendLatexToPython(latex) {{
                    // 检查bridge对象是否存在
                    if (typeof pyBridge !== 'undefined') {{
                        pyBridge.send_latex(latex);
                    }}
                }}
                
                // 重写获取LaTeX内容的函数
                function getLatexContent() {{
                    // 根据编辑器类型调用不同的方法
                    if (typeof getLatexContentImpl !== 'undefined') {{
                        return getLatexContentImpl();
                    }} else if (typeof getLatexContent === 'function') {{
                        return getLatexContent();
                    }} else {{
                        return "";
                    }}
                }}
                
                // 重写清空编辑器内容的函数
                function clearEditor() {{
                    // 根据编辑器类型调用不同的方法
                    if (typeof clearEditorImpl !== 'undefined') {{
                        clearEditorImpl();
                    }} else if (typeof clearEditor === 'function') {{
                        clearEditor();
                    }}
                }}
            </script>
            """
            
            # 将桥接代码插入到HTML内容中
            html_content = html_content.replace('</head>', js_bridge + '</head>')
            
            # 设置HTML内容
            self.webview.setHtml(html_content, QUrl("about:blank"))
            
            # 设置WebChannel并注册对象
            self.webview.page().setWebChannel(self.web_channel)
            self.web_channel.registerObject('pyBridge', self.bridge)
        
    def switch_renderer(self, index):
        """切换渲染器实现"""
        current_preference = self.renderer_combo.itemData(index)
        if current_preference == 0:
            self.load_editor()
        if current_preference == 1:
            github_addr = 'https://geek-docs.com/python/python-ask-answer/208_hk_1709764864.html'
            if sys.platform == 'win32':
                os.system('start ' + github_addr)
            if sys.platform == 'linux':
                os.system('xdg-open ' + github_addr)
            if sys.platform == 'darwin':
                os.system('open ' + github_addr)

    def get_latex_code(self):
        """获取当前编辑器的LaTeX代码"""
        # 执行JavaScript获取内容
        self.webview.page().runJavaScript("getLatexContent();", self.handle_latex_result)

    def handle_latex_result(self, result):
        """处理从编辑器获取的LaTeX代码"""
        if result:
            # 在单行文本框中显示LaTeX代码
            self.latex_display.setText(result)
            
            # 调用calc.py的transform_latex_to_sympy方法
            try:
                # 获取Sympy表达式
                sympy_expr = calc.transform_latex_to_sympy(result)
                
                # 将Sympy表达式转换为字符串
                sympy_result = str(sympy_expr)
                print('sympy_result=' + sympy_result)
                # 在单行文本框中显示Sympy表达式
                self.sympy_display.setText(sympy_result)
            except Exception as e:
                self.sympy_display.setText(f"转换错误: {str(e)}")
            
            print("获取的 LaTeX 代码:", result)  # 可在控制台查看
            
            # 渲染LaTeX代码
            self.render_latex(result, '')

    def handle_latex_from_js(self, latex):
        """处理从JavaScript发送的LaTeX代码"""
        if latex:
            # 在单行文本框中显示LaTeX代码
            self.latex_display.setText(latex)
            
            # 调用calc.py的transform_latex_to_sympy方法
            try:
                # 获取Sympy表达式
                sympy_expr = calc.transform_latex_to_sympy(latex)
                
                # 将Sympy表达式转换为字符串
                sympy_result = str(sympy_expr)
                
                # 在单行文本框中显示Sympy表达式
                self.sympy_display.setText(sympy_result)
            except Exception as e:
                self.sympy_display.setText(f"转换错误: {str(e)}")
            
            print("从JS获取的 LaTeX 代码:", latex)  # 可在控制台查看
            
            # 渲染LaTeX代码
            self.render_latex(latex, '')

    def convert_latex_to_sympy(self):
        """将LaTeX转换为Sympy"""
        latex_str = self.latex_display.text()
        if not latex_str:
            self.sympy_display.setText("请先输入LaTeX表达式")
            return
            
        try:
            # 调用calc.py的transform_latex_to_sympy方法
            sympy_expr = calc.transform_latex_to_sympy(latex_str)
            self.sympy_display.setText(str(sympy_expr))
            
            # 渲染LaTeX代码
            self.render_latex(latex_str, '')
        except Exception as e:
            self.sympy_display.setText(f"转换错误: {str(e)}")

    def convert_sympy_to_latex(self):
        """将Sympy转换为LaTeX"""
        sympy_str = self.sympy_display.text()
        if not sympy_str:
            self.latex_display.setText("请先输入Sympy表达式")
            return
            
        try:
            # 调用calc.py的transform_sympy_to_latex方法
            latex_expr = calc.transform_sympy_to_latex(sympy_str)
            self.latex_display.setText(latex_expr)
            
            # 渲染生成的LaTeX代码
            self.render_latex(latex_expr, '')
        except Exception as e:
            self.latex_display.setText(f"转换错误: {str(e)}")

    def evaluate_expression(self):
        """计算表达式"""
        latex_str = self.latex_display.text()
        sympy_str = self.sympy_display.text()
        
        # 如果两个输入框都为空
        if not latex_str and not sympy_str:
            self.numerical_result.setText("请先输入表达式")
            self.analytical_result.setText("")
            return
        
        # 如果Sympy字符串为空但LaTeX字符串不为空
        if not sympy_str and latex_str:
            # 自动调用LaTeX到Sympy转换
            self.convert_latex_to_sympy()
            # 获取转换后的Sympy字符串
            sympy_str = self.sympy_display.text()
        
        # 如果LaTeX字符串为空但Sympy字符串不为空
        if not latex_str and sympy_str:
            # 自动调用Sympy到LaTeX转换
            self.convert_sympy_to_latex()
            # 获取转换后的LaTeX字符串
            latex_str = self.latex_display.text()
        
        # 如果表达式以"转换错误:"开头，说明之前有错误
        if sympy_str.startswith("转换错误:"):
            self.numerical_result.setText("请先获取有效的Sympy表达式")
            self.analytical_result.setText("")
            return
        
        try:
            # 调用calc.py的evaluation_expression方法
            result = calc.evaluation_expression_value(sympy_str)
            result_analytical = calc.evaluation_expression_analytic(sympy_str)
            result_latex = calc.transform_sympy_to_latex(result_analytical)
            
            # 处理计算结果
            if isinstance(result, (int, float)):
                # 如果是整数或浮点数
                if isinstance(result, int):
                    self.numerical_result.setText(str(result))
                else:
                    # 浮点数检查是否为整数
                    if result.is_integer():
                        self.numerical_result.setText(str(int(result)))
                    else:
                        # 保留6位小数
                        self.numerical_result.setText(f"{result:.6f}")
            else:
                # 其他类型直接转换为字符串
                self.numerical_result.setText(str(result))
            
            self.analytical_result.setText(str(result_analytical))
            
            # 渲染解析解的LaTeX代码
            self.render_latex(result_latex, latex_str)
            
        except Exception as e:
            self.numerical_result.setText(f"计算错误: {str(e)}")
            self.analytical_result.setText("")

    def render_latex(self, latex_str, ques_latex_str):
        """渲染LaTeX公式到预览区，仅显示结果输出部分"""
        if not latex_str:
            return
            
        # 创建自定义HTML结构，包含MathJax库
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>LaTeX 渲染结果</title>
            
            <script id="MathJax-script" async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
            <style>
                body {{
                    margin: 0;
                    padding: 0;
                    background-color: white;
                }}
                .output-container {{
                    width: 100%;
                    height: 100vh;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                }}
                .output-content {{
                    font-size: 24px;
                    text-align: center;
                }}
            </style>
        </head>
        <body>
            <div class="output-container">
                <div class="output-content">
                    \\[ {ques_latex_str} = {latex_str} \\]
                </div>
            </div>
        </body>
        </html>
        """
        
        # 加载自定义HTML内容
        self.preview_webview.setHtml(html_content)

    def clear_content(self):
        """清空所有内容"""
        # 清空网页编辑器内容
        self.webview.page().runJavaScript("clearEditor();")
        # 清空LaTeX代码框
        self.latex_display.clear()
        # 清空Sympy表达式框
        self.sympy_display.clear()
        # 清空数值解框
        self.numerical_result.clear()
        # 清空解析解框
        self.analytical_result.clear()
        # 清空预览区
        self.preview_webview.setHtml("<html><body></body></html>")

    def copy_to_clipboard(self):
        """复制Sympy表达式到剪贴板"""
        # 将Sympy表达式复制到剪贴板
        clipboard = QApplication.clipboard()
        clipboard.setText(self.sympy_display.text())

