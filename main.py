import sys
import os
from PyQt5.QtWidgets import QApplication, QMessageBox, QSplashScreen
from PyQt5.QtGui import QPixmap, QFont, QIcon
from PyQt5.QtCore import Qt, QTimer

from login_ui import LoginRegisterUI
from user_ui import UserInterface
from admin_ui import AdminInterface
from database import Database
from model_handler import ModelHandler

class DigitClassificationSystem:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setStyle("Fusion")  # 使用Fusion样式，外观更现代
        
        # 设置应用程序图标和样式
        self.app.setWindowIcon(QIcon("icon.png"))
        self.app.setFont(QFont("Microsoft YaHei UI", 9))
        
        # 初始化数据库
        self.db = Database()

        # 初始化模型处理器
        self.model_handler = ModelHandler()
        
        # 创建上传目录
        os.makedirs("uploaded_images", exist_ok=True)
        
        # 初始化登录界面
        self.login_ui = LoginRegisterUI(self.handle_login)
        # 连接注册信号
        self.login_ui.register_signal.connect(self.handle_register)
        
        # 当前用户信息
        self.current_user = None
        
        # 用户或管理员界面
        self.user_ui = None
        self.admin_ui = None
    
    def show_splash_screen(self):
        """显示启动画面"""
        # 如果没有自定义的启动画面图像，则创建简单的文本启动画面
        splash_pix = QPixmap(400, 300)
        splash_pix.fill(Qt.white)
        
        splash = QSplashScreen(splash_pix, Qt.WindowStaysOnTopHint)
        splash.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint)
        
        # 添加文本
        splash.showMessage("<h1>手写数字分类系统</h1><p>正在加载模型和资源...</p>", 
                          Qt.AlignCenter, Qt.black)
        
        splash.show()
        self.app.processEvents()
        
        # 模拟加载过程
        QTimer.singleShot(2000, splash.close)
        QTimer.singleShot(2000, self.show_login)
        
        return splash
    
    def show_login(self):
        """显示登录界面"""
        self.login_ui.show()
    
    def handle_login(self, username, password):
        """处理登录逻辑"""
        user = self.db.authenticate_user(username, password)
        
        if user:
            self.current_user = user
            self.login_ui.hide()
            
            # 根据用户类型显示不同的界面
            if user['is_admin']:
                self.show_admin_interface()
            else:
                self.show_user_interface()
                
            return True
        else:
            self.login_ui.show_error("登录失败：用户名或密码错误")
            return False
    
    def handle_register(self, username, password):
        """处理注册逻辑"""
        success = self.db.register_user(username, password)
        
        if success:
            self.login_ui.show_success("注册成功，请登录")
            return True
        else:
            self.login_ui.show_error("注册失败：用户名已存在")
            return False
    
    def show_user_interface(self):
        """显示普通用户界面"""
        self.user_ui = UserInterface(self.current_user, self.db, self.model_handler)
        self.user_ui.logout_signal.connect(self.handle_logout)
        self.user_ui.show()
    
    def show_admin_interface(self):
        """显示管理员界面"""
        self.admin_ui = AdminInterface(self.current_user, self.db)
        self.admin_ui.logout_signal.connect(self.handle_logout)
        self.admin_ui.show()
    
    def handle_logout(self):
        """处理注销逻辑"""
        self.current_user = None
        
        # 关闭当前界面
        if self.user_ui:
            self.user_ui.close()
            self.user_ui = None
        
        if self.admin_ui:
            self.admin_ui.close()
            self.admin_ui = None
        
        # 重置登录界面
        self.login_ui.reset_fields()
        self.login_ui.show()
    
    def run(self):
        """运行应用程序"""
        splash = self.show_splash_screen()
        return self.app.exec_()

# 主程序入口
if __name__ == "__main__":
    system = DigitClassificationSystem()
    sys.exit(system.run())
