from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                            QPushButton, QMessageBox, QTabWidget, QSplitter, 
                            QTableWidget, QTableWidgetItem, QHeaderView, 
                            QTextEdit, QScrollArea, QDialog, QFormLayout, 
                            QLineEdit, QDialogButtonBox)
from PyQt5.QtGui import QFont, QPixmap, QIcon
from PyQt5.QtCore import Qt, QSize, pyqtSignal

class UserAddDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("添加新用户")
        self.setMinimumWidth(300)
        
        # 创建表单布局
        layout = QFormLayout(self)
        
        # 用户名
        self.username_edit = QLineEdit()
        layout.addRow("用户名:", self.username_edit)
        
        # 密码
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.Password)
        layout.addRow("密码:", self.password_edit)
        
        # 确认密码
        self.confirm_password_edit = QLineEdit()
        self.confirm_password_edit.setEchoMode(QLineEdit.Password)
        layout.addRow("确认密码:", self.confirm_password_edit)
        
        # 是否是管理员
        self.is_admin = QLineEdit()
        self.is_admin.setText("0")
        layout.addRow("管理员 (0/1):", self.is_admin)
        
        # 按钮
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.check_and_accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def check_and_accept(self):
        # 检查输入
        username = self.username_edit.text().strip()
        password = self.password_edit.text().strip()
        confirm_password = self.confirm_password_edit.text().strip()
        is_admin_text = self.is_admin.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, "错误", "用户名和密码不能为空")
            return
        
        if password != confirm_password:
            QMessageBox.warning(self, "错误", "两次输入的密码不一致")
            return
        
        try:
            is_admin = int(is_admin_text)
            if is_admin not in [0, 1]:
                raise ValueError("管理员必须为0或1")
        except ValueError:
            QMessageBox.warning(self, "错误", "管理员必须为0或1")
            return
        
        self.accept()
    
    def get_user_info(self):
        return {
            "username": self.username_edit.text().strip(),
            "password": self.password_edit.text().strip(),
            "is_admin": int(self.is_admin.text().strip())
        }

class AdminInterface(QMainWindow):
    logout_signal = pyqtSignal()
    
    def __init__(self, user_info, db):
        super().__init__()
        self.user_info = user_info
        self.db = db
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle(f"手写数字分类系统 - 管理员面板")
        self.setMinimumSize(1000, 600)
        
        # 设置全局样式
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QLabel {
                color: #333333;
            }
            QPushButton {
                background-color: #4a86e8;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3a76d8;
            }
            QPushButton:pressed {
                background-color: #2a66c8;
            }
            QPushButton#deleteBtn {
                background-color: #e74c3c;
            }
            QPushButton#deleteBtn:hover {
                background-color: #c0392b;
            }
            QTabWidget::pane {
                border: 1px solid #cccccc;
                background-color: white;
                border-radius: 4px;
            }
            QTabBar::tab {
                background-color: #e5e5e5;
                padding: 8px 16px;
                margin-right: 2px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
            }
            QTabBar::tab:selected {
                background-color: white;
                border: 1px solid #cccccc;
                border-bottom: 1px solid white;
            }
            QTableWidget {
                border: 1px solid #cccccc;
                border-radius: 4px;
                background-color: white;
                alternate-background-color: #f9f9f9;
                gridline-color: #dddddd;
                selection-background-color: #4a86e8;
                selection-color: white;
            }
            QHeaderView::section {
                background-color: #e5e5e5;
                padding: 5px;
                border: 1px solid #cccccc;
                font-weight: bold;
            }
            QTextEdit {
                border: 1px solid #cccccc;
                border-radius: 4px;
                background-color: white;
                padding: 4px;
            }
        """)
        
        # 创建中央小部件和布局
        central_widget = QWidget()
        main_layout = QVBoxLayout()
        
        # 创建选项卡小部件
        tab_widget = QTabWidget()
        
        # 创建用户管理选项卡
        user_tab = QWidget()
        tab_widget.addTab(user_tab, "用户管理")
        
        # 创建留言管理选项卡
        message_tab = QWidget()
        tab_widget.addTab(message_tab, "留言管理")
        
        # 设置用户管理选项卡内容
        self.setup_user_tab(user_tab)
        
        # 设置留言管理选项卡内容
        self.setup_message_tab(message_tab)
        
        # 顶部工具栏
        toolbar = QWidget()
        toolbar_layout = QHBoxLayout()
        
        # 管理员信息
        admin_label = QLabel(f"管理员: {self.user_info['username']}")
        admin_label.setStyleSheet("font-weight: bold;")
        
        # 注销按钮
        logout_btn = QPushButton("注销")
        logout_btn.clicked.connect(self.logout)
        
        toolbar_layout.addWidget(admin_label)
        toolbar_layout.addStretch()
        toolbar_layout.addWidget(logout_btn)
        toolbar.setLayout(toolbar_layout)
        
        # 将小部件添加到主布局
        main_layout.addWidget(toolbar)
        main_layout.addWidget(tab_widget)
        
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)
    
    def setup_user_tab(self, tab):
        layout = QVBoxLayout()
        
        # 创建用户列表表格
        self.user_table = QTableWidget()
        self.user_table.setColumnCount(4)
        self.user_table.setHorizontalHeaderLabels(["ID", "用户名", "管理员", "创建时间"])
        self.user_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.user_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self.user_table.setAlternatingRowColors(True)
        self.user_table.setSelectionBehavior(QTableWidget.SelectRows)
        
        # 添加按钮
        button_layout = QHBoxLayout()
        add_user_btn = QPushButton("添加用户")
        add_user_btn.clicked.connect(self.add_user)
        
        delete_user_btn = QPushButton("删除用户")
        delete_user_btn.setObjectName("deleteBtn")
        delete_user_btn.clicked.connect(self.delete_user)
        
        refresh_btn = QPushButton("刷新")
        refresh_btn.clicked.connect(self.load_users)
        
        button_layout.addWidget(add_user_btn)
        button_layout.addWidget(delete_user_btn)
        button_layout.addStretch()
        button_layout.addWidget(refresh_btn)
        
        layout.addWidget(self.user_table)
        layout.addLayout(button_layout)
        
        tab.setLayout(layout)
        
        # 加载用户列表
        self.load_users()
    
    def setup_message_tab(self, tab):
        layout = QVBoxLayout()
        
        # 创建留言滚动区域
        messages_scroll = QScrollArea()
        messages_scroll.setWidgetResizable(True)
        messages_content = QWidget()
        self.messages_layout = QVBoxLayout(messages_content)
        messages_scroll.setWidget(messages_content)
        
        # 刷新按钮
        refresh_btn = QPushButton("刷新留言")
        refresh_btn.clicked.connect(self.load_messages)
        
        layout.addWidget(messages_scroll)
        layout.addWidget(refresh_btn, alignment=Qt.AlignRight)
        
        tab.setLayout(layout)
        
        # 加载留言
        self.load_messages()
    
    def load_users(self):
        """加载用户列表"""
        users = self.db.get_all_users()
        
        self.user_table.setRowCount(len(users))
        
        for row, user in enumerate(users):
            # ID
            id_item = QTableWidgetItem(str(user['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            id_item.setFlags(id_item.flags() & ~Qt.ItemIsEditable)  # 设为只读
            self.user_table.setItem(row, 0, id_item)
            
            # 用户名
            username_item = QTableWidgetItem(user['username'])
            username_item.setFlags(username_item.flags() & ~Qt.ItemIsEditable)  # 设为只读
            self.user_table.setItem(row, 1, username_item)
            
            # 是否是管理员
            is_admin_item = QTableWidgetItem("是" if user['is_admin'] else "否")
            is_admin_item.setTextAlignment(Qt.AlignCenter)
            is_admin_item.setFlags(is_admin_item.flags() & ~Qt.ItemIsEditable)  # 设为只读
            self.user_table.setItem(row, 2, is_admin_item)
            
            # 创建时间
            time_item = QTableWidgetItem(user['created_at'])
            time_item.setFlags(time_item.flags() & ~Qt.ItemIsEditable)  # 设为只读
            self.user_table.setItem(row, 3, time_item)
    
    def add_user(self):
        """添加新用户"""
        dialog = UserAddDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            user_info = dialog.get_user_info()
            
            # 向数据库添加用户
            success = self.db.register_user(
                user_info["username"], 
                user_info["password"]
            )
            
            if success:
                QMessageBox.information(self, "成功", "用户已成功添加")
                self.load_users()  # 刷新用户列表
            else:
                QMessageBox.warning(self, "错误", "添加用户失败，用户名可能已存在")
    
    def delete_user(self):
        """删除用户"""
        selected_rows = self.user_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "错误", "请先选择要删除的用户")
            return
        
        # 获取选中的行
        row = selected_rows[0].row()
        user_id = int(self.user_table.item(row, 0).text())
        username = self.user_table.item(row, 1).text()
        
        # 如果是admin用户，禁止删除
        if username == "admin":
            QMessageBox.warning(self, "错误", "不能删除管理员账号")
            return
        
        # 确认删除
        confirm = QMessageBox.question(
            self, "确认删除", 
            f"确定要删除用户 '{username}' 吗？此操作不可撤销。",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if confirm == QMessageBox.Yes:
            success = self.db.delete_user(user_id)
            
            if success:
                QMessageBox.information(self, "成功", f"用户 '{username}' 已成功删除")
                self.load_users()  # 刷新用户列表
            else:
                QMessageBox.warning(self, "错误", "删除用户失败")
    
    def load_messages(self):
        """加载所有用户的留言"""
        # 清除当前布局中的所有部件
        while self.messages_layout.count():
            item = self.messages_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        
        # 获取所有消息
        messages = self.db.get_messages_with_replies()
        
        if not messages:
            no_messages = QLabel("暂无留言")
            no_messages.setAlignment(Qt.AlignCenter)
            no_messages.setStyleSheet("padding: 20px;")
            self.messages_layout.addWidget(no_messages)
            return
        
        # 显示每条消息
        for message in messages:
            message_widget = QWidget()
            message_widget.setStyleSheet("""
                background-color: white;
                border: 1px solid #cccccc;
                border-radius: 4px;
                margin-bottom: 10px;
                padding: 10px;
            """)
            
            message_layout = QVBoxLayout()
            
            # 消息头部
            header_layout = QHBoxLayout()
            username_label = QLabel(f"<b>{message['username']}</b>")
            time_label = QLabel(message['created_at'])
            time_label.setStyleSheet("color: #888888;")
            
            header_layout.addWidget(username_label)
            header_layout.addStretch()
            header_layout.addWidget(time_label)
            
            # 消息内容
            content_layout = QVBoxLayout()
            content_label = QLabel(message['message'])
            content_label.setWordWrap(True)
            content_layout.addWidget(content_label)
            
            # 如果有图像预测，显示结果
            if message['prediction'] is not None:
                prediction_label = QLabel(f"识别结果: {message['prediction']} (置信度: {message['confidence']:.2f}%)")
                prediction_label.setStyleSheet("color: #4a86e8; margin-top: 5px;")
                content_layout.addWidget(prediction_label)
                
                # 如果有图像路径，显示图像
                if message['image_path']:
                    image_layout = QHBoxLayout()
                    image_link = QPushButton("查看图像")
                    
                    # 使用闭包保存图像路径
                    def create_image_viewer(image_path):
                        return lambda: self.view_image(image_path)
                    
                    image_link.clicked.connect(create_image_viewer(message['image_path']))
                    image_layout.addWidget(image_link)
                    image_layout.addStretch()
                    content_layout.addLayout(image_layout)
            
            # 回复部分
            replies_widget = QWidget()
            replies_layout = QVBoxLayout()
            
            if message['replies']:
                replies_label = QLabel("回复:")
                replies_label.setStyleSheet("font-weight: bold; margin-top: 10px;")
                replies_layout.addWidget(replies_label)
                
                for reply in message['replies']:
                    reply_widget = QWidget()
                    reply_widget.setStyleSheet("""
                        background-color: #f0f0f0;
                        border-radius: 4px;
                        margin-top: 5px;
                        padding: 5px;
                    """)
                    
                    reply_layout = QVBoxLayout()
                    
                    reply_header = QHBoxLayout()
                    reply_username = QLabel(f"<b>{reply['username']}</b>")
                    
                    # 管理员标识
                    if reply['is_admin']:
                        admin_label = QLabel("管理员")
                        admin_label.setStyleSheet("color: #e74c3c; font-weight: bold;")
                        reply_header.addWidget(reply_username)
                        reply_header.addWidget(admin_label)
                    else:
                        reply_header.addWidget(reply_username)
                    
                    reply_header.addStretch()
                    reply_time = QLabel(reply['created_at'])
                    reply_time.setStyleSheet("color: #888888;")
                    reply_header.addWidget(reply_time)
                    
                    reply_content = QLabel(reply['reply'])
                    reply_content.setWordWrap(True)
                    
                    reply_layout.addLayout(reply_header)
                    reply_layout.addWidget(reply_content)
                    
                    reply_widget.setLayout(reply_layout)
                    replies_layout.addWidget(reply_widget)
            
            # 添加回复文本框和按钮
            reply_input_layout = QHBoxLayout()
            reply_text = QTextEdit()
            reply_text.setObjectName(f"reply_{message['id']}")
            reply_text.setPlaceholderText("添加管理员回复...")
            reply_text.setMaximumHeight(60)
            
            reply_btn = QPushButton("回复")
            reply_btn.setMaximumWidth(80)
            
            # 使用闭包保存消息ID
            def create_reply_function(message_id):
                return lambda: self.add_reply(message_id)
            
            reply_btn.clicked.connect(create_reply_function(message['id']))
            
            reply_input_layout.addWidget(reply_text)
            reply_input_layout.addWidget(reply_btn)
            
            replies_layout.addLayout(reply_input_layout)
            replies_widget.setLayout(replies_layout)
            
            # 将所有部分添加到消息布局
            message_layout.addLayout(header_layout)
            message_layout.addLayout(content_layout)
            message_layout.addWidget(replies_widget)
            
            message_widget.setLayout(message_layout)
            self.messages_layout.addWidget(message_widget)
        
        # 添加一个弹性空间
        self.messages_layout.addStretch()
    
    def add_reply(self, message_id):
        """添加对消息的回复"""
        # 找到对应的文本编辑器
        reply_text_widget = self.findChild(QTextEdit, f"reply_{message_id}")
        if not reply_text_widget:
            return
        
        reply_text = reply_text_widget.toPlainText().strip()
        
        if not reply_text:
            QMessageBox.warning(self, "错误", "回复内容不能为空")
            return
        
        success = self.db.add_reply(message_id, self.user_info['id'], reply_text)
        
        if success:
            QMessageBox.information(self, "成功", "回复已添加")
            self.load_messages()  # 刷新留言板
        else:
            QMessageBox.warning(self, "错误", "添加回复失败")
    
    def view_image(self, image_path):
        """查看图像"""
        try:
            # 创建一个对话框显示图像
            dialog = QDialog(self)
            dialog.setWindowTitle("图像预览")
            dialog.resize(400, 400)
            
            layout = QVBoxLayout()
            
            image_label = QLabel()
            pixmap = QPixmap(image_path)
            
            # 缩放图像以适应对话框，保持纵横比
            pixmap = pixmap.scaled(380, 380, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            
            image_label.setPixmap(pixmap)
            image_label.setAlignment(Qt.AlignCenter)
            
            layout.addWidget(image_label)
            
            close_btn = QPushButton("关闭")
            close_btn.clicked.connect(dialog.accept)
            
            layout.addWidget(close_btn, alignment=Qt.AlignRight)
            
            dialog.setLayout(layout)
            dialog.exec_()
        except Exception as e:
            QMessageBox.warning(self, "错误", f"无法显示图像: {str(e)}")
    
    def logout(self):
        self.logout_signal.emit()
        self.close()
