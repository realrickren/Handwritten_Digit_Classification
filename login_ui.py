from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                                QPushButton, QLineEdit, QMessageBox, QStackedWidget)
from PyQt5.QtGui import QFont, QColor, QPalette, QPixmap, QIcon
from PyQt5.QtCore import Qt, QSize, pyqtSignal

class LoginRegisterUI(QWidget):
    register_signal = pyqtSignal(str, str)
    
    def __init__(self, on_login_success):
        super().__init__()
        self.on_login_success = on_login_success
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle("手写数字分类系统 - 登录/注册")
        self.setMinimumSize(800, 500)  # 增加窗口大小

        # 设置窗口样式
        self.setStyleSheet("""
            QWidget {
                background-color: #f5f5f5;
                font-family: "Microsoft YaHei", Arial;
                font-size: 11pt;
            }
            QLabel {
                color: #333333;
                font-size: 11pt;
            }
            QPushButton {
                background-color: #4a86e8;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 11pt;
            }
            QPushButton:hover {
                background-color: #3a76d8;
            }
            QPushButton:pressed {
                background-color: #2a66c8;
            }
            QLineEdit {
                padding: 10px;
                border: 1px solid #cccccc;
                border-radius: 4px;
                background-color: white;
                font-size: 11pt;
            }
            QLineEdit:focus {
                border: 1px solid #4a86e8;
            }
        """)
        
        # 创建堆叠小部件来切换登录和注册界面
        self.stacked_widget = QStackedWidget()
        
        # 创建登录页面
        self.login_widget = QWidget()
        self.create_login_page()
        
        # 创建注册页面
        self.register_widget = QWidget()
        self.create_register_page()
        
        # 添加页面到堆叠小部件
        self.stacked_widget.addWidget(self.login_widget)
        self.stacked_widget.addWidget(self.register_widget)
        
        # 设置布局
        main_layout = QVBoxLayout()
        main_layout.addWidget(self.stacked_widget)
        self.setLayout(main_layout)
    
    def create_login_page(self):
        layout = QVBoxLayout()
        
        # 标题
        title_label = QLabel("手写数字分类系统")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 24px; color: #4a86e8; margin: 20px 0; font-weight: bold;")
        
        # 登录表单
        form_layout = QVBoxLayout()
        
        # 用户名
        username_layout = QVBoxLayout()
        username_label = QLabel("用户名:")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("请输入用户名")
        username_layout.addWidget(username_label)
        username_layout.addWidget(self.username_input)
        
        # 密码
        password_layout = QVBoxLayout()
        password_label = QLabel("密码:")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("请输入密码")
        self.password_input.setEchoMode(QLineEdit.Password)
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_input)
        
        # 按钮
        button_layout = QHBoxLayout()
        login_button = QPushButton("登录")
        login_button.clicked.connect(self.login)
        switch_to_register_button = QPushButton("注册新账号")
        login_button.setStyleSheet("""
            background-color: transparent;
            color: #4a86e8;
            text-decoration: underline;
            border: none;
            font-weight: normal;
        """)
        switch_to_register_button.setStyleSheet("""
            background-color: transparent;
            color: #4a86e8;
            text-decoration: underline;
            border: none;
            font-weight: normal;
        """)
        switch_to_register_button.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))
        button_layout.addWidget(login_button)
        button_layout.addWidget(switch_to_register_button)
        
        # 添加到表单布局
        form_layout.addLayout(username_layout)
        form_layout.addLayout(password_layout)
        form_layout.addLayout(button_layout)
        
        # 设置表单边距和间距
        form_widget = QWidget()
        form_widget.setLayout(form_layout)
        form_widget.setStyleSheet("background-color: white; border-radius: 8px; padding: 20px;")
        
        # 添加到主布局
        layout.addWidget(title_label)
        layout.addWidget(form_widget)
        layout.addStretch()
        
        self.login_widget.setLayout(layout)
    
    def create_register_page(self):
        layout = QVBoxLayout()
        
        # 标题
        title_label = QLabel("注册新账号")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 24px; color: #4a86e8; margin: 20px 0; font-weight: bold;")
        
        # 注册表单
        form_layout = QVBoxLayout()
        
        # 用户名
        username_layout = QVBoxLayout()
        username_label = QLabel("用户名:")
        self.reg_username_input = QLineEdit()
        self.reg_username_input.setPlaceholderText("请输入用户名")
        username_layout.addWidget(username_label)
        username_layout.addWidget(self.reg_username_input)
        
        # 密码
        password_layout = QVBoxLayout()
        password_label = QLabel("密码:")
        self.reg_password_input = QLineEdit()
        self.reg_password_input.setPlaceholderText("请输入密码")
        self.reg_password_input.setEchoMode(QLineEdit.Password)
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.reg_password_input)
        
        # 确认密码
        confirm_password_layout = QVBoxLayout()
        confirm_password_label = QLabel("确认密码:")
        self.reg_confirm_password_input = QLineEdit()
        self.reg_confirm_password_input.setPlaceholderText("请再次输入密码")
        self.reg_confirm_password_input.setEchoMode(QLineEdit.Password)
        confirm_password_layout.addWidget(confirm_password_label)
        confirm_password_layout.addWidget(self.reg_confirm_password_input)
        
        # 按钮
        button_layout = QHBoxLayout()
        register_button = QPushButton("注册")
        register_button.setStyleSheet("""
            background-color: transparent;
            color: #4a86e8;
            text-decoration: underline;
            border: none;
            font-weight: normal;
        """)
        register_button.clicked.connect(self.register)
        switch_to_login_button = QPushButton("返回登录")
        switch_to_login_button.setStyleSheet("""
            background-color: transparent;
            color: #4a86e8;
            text-decoration: underline;
            border: none;
            font-weight: normal;
        """)

        switch_to_login_button.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0))
        button_layout.addWidget(register_button)
        button_layout.addWidget(switch_to_login_button)
        
        # 添加到表单布局
        form_layout.addLayout(username_layout)
        form_layout.addLayout(password_layout)
        form_layout.addLayout(confirm_password_layout)
        form_layout.addLayout(button_layout)
        
        # 设置表单边距和间距
        form_widget = QWidget()
        form_widget.setLayout(form_layout)
        form_widget.setStyleSheet("background-color: white; border-radius: 8px; padding: 20px;")
        
        # 添加到主布局
        layout.addWidget(title_label)
        layout.addWidget(form_widget)
        layout.addStretch()
        
        self.register_widget.setLayout(layout)
    
    def login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, "登录失败", "用户名和密码不能为空")
            return
        
        # 将登录请求传递给主应用
        self.on_login_success(username, password)
    
    def register(self):
        username = self.reg_username_input.text().strip()
        password = self.reg_password_input.text().strip()
        confirm_password = self.reg_confirm_password_input.text().strip()
        
        if not username or not password or not confirm_password:
            QMessageBox.warning(self, "注册失败", "所有字段都是必填的")
            return
        
        if password != confirm_password:
            QMessageBox.warning(self, "注册失败", "两次输入的密码不一致")
            return
        
        # 发出信号，传递注册信息
        self.register_signal.emit(username, password)
    
    def show_error(self, message):
        QMessageBox.critical(self, "错误", message)
    
    def show_success(self, message):
        QMessageBox.information(self, "成功", message)
        self.stacked_widget.setCurrentIndex(0)  # 返回登录页面
        
    def reset_fields(self):
        self.username_input.clear()
        self.password_input.clear()
        self.reg_username_input.clear()
        self.reg_password_input.clear()
        self.reg_confirm_password_input.clear()
