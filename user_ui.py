import os
import shutil
from datetime import datetime
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                            QPushButton, QFileDialog, QMessageBox, QTabWidget, 
                            QTextEdit, QListWidget, QListWidgetItem, QSplitter,
                            QFrame, QScrollArea, QGridLayout, QSizePolicy)
from PyQt5.QtGui import QFont, QPixmap, QImage, QPainter, QPen, QColor, QPainter
from PyQt5.QtCore import Qt, QSize, pyqtSignal, QPoint
from PIL import ImageOps, Image
import numpy as np
from qimage2ndarray import rgb_view

class DrawingWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.reset_canvas()

    def init_ui(self):
        self.setMinimumSize(350, 350)
        self.setStyleSheet("background-color: white; border: 1px solid #cccccc;")

    def reset_canvas(self):
        self.drawing = False
        self.last_point = QPoint()
        self.image = QImage(self.size(), QImage.Format_RGB32)
        self.image.fill(Qt.white)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawImage(0, 0, self.image)

        # 仅在空白画布时显示提示文字
        if self.image.allGray():
            painter.setPen(QColor(200, 200, 200, 150))
            painter.setFont(QFont("Arial", 14))
            painter.drawText(self.rect(), Qt.AlignCenter, "请在此处绘制数字\n尽量填满区域")

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drawing = True
            self.last_point = event.pos()

            # 立即绘制第一个点
            painter = QPainter(self.image)
            painter.setPen(QPen(Qt.black, 14, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            painter.drawPoint(self.last_point)
            self.update()

    def mouseMoveEvent(self, event):
        if (event.buttons() & Qt.LeftButton) and self.drawing:
            painter = QPainter(self.image)
            painter.setPen(QPen(Qt.black, 14, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            painter.drawLine(self.last_point, event.pos())
            self.last_point = event.pos()
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drawing = False
            
    def resizeEvent(self, event):
        if hasattr(self, 'image'):
            # 创建新的图像，保持原有内容
            new_image = QImage(self.size(), QImage.Format_RGB32)
            new_image.fill(Qt.white)
            
            # 绘制原有的内容
            painter = QPainter(new_image)
            painter.drawImage(0, 0, self.image)
            self.image = new_image
            
    def get_image(self):
        return self.image

    def get_pil_image(self):
        """转换QImage为PIL图像"""
        qimage = self.image.convertToFormat(QImage.Format_RGB32)
        buffer = qimage.bits().asstring(qimage.byteCount())
        pil_image = Image.frombytes(
            "RGBA",
            (qimage.width(), qimage.height()),
            buffer,
            "raw", "RGBA"
        )
        return pil_image.convert('L')

class UserInterface(QMainWindow):
    logout_signal = pyqtSignal()
    
    def __init__(self, user_info, db, model_handler):
        super().__init__()
        self.user_info = user_info
        self.db = db
        self.model_handler = model_handler
        self.uploaded_image_path = None
        self.prediction_results = None
        
        # 确保上传图像目录存在
        self.uploads_dir = "uploaded_images"
        os.makedirs(self.uploads_dir, exist_ok=True)
        
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle(f"手写数字分类系统 - 欢迎，{self.user_info['username']}")
        self.setMinimumSize(1400, 1000)  # 增加窗口大小
        
        # 设置全局样式
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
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
            QTabWidget::pane {
                border: 1px solid #cccccc;
                background-color: white;
                border-radius: 4px;
            }
            QTabBar::tab {
                background-color: #e5e5e5;
                
                padding: 10px 20px;
                margin-right: 2px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                font-size: 11pt;
            }
            QTabBar::tab:selected {
                background-color: white;
                border: 1px solid #cccccc;
                border-bottom: 1px solid white;
            }
            QTextEdit {
                font-size: 11pt;
                padding: 8px;
                border: 1px solid #cccccc;
                border-radius: 4px;
            }
        """)
        
        # 创建中央小部件和布局
        central_widget = QWidget()
        main_layout = QVBoxLayout()
        
        # 创建选项卡小部件
        tab_widget = QTabWidget()

        tab_widget.setStyleSheet("""
            QTabBar::tab {
                min-width: 300px;
            }
                            """)
        
        # 创建分类识别选项卡
        classification_tab = QWidget()
        tab_widget.addTab(classification_tab, "手写数字分类")
        
        # 创建留言板选项卡
        message_board_tab = QWidget()
        tab_widget.addTab(message_board_tab, "留言板")
        
        # 设置分类识别选项卡内容
        self.setup_classification_tab(classification_tab)
        
        # 设置留言板选项卡内容
        self.setup_message_board_tab(message_board_tab)
        
        # 顶部工具栏
        toolbar = QWidget()
        toolbar_layout = QHBoxLayout()
        
        # 用户信息
        user_label = QLabel(f"当前用户: {self.user_info['username']}")
        user_label.setStyleSheet("font-weight: bold;")
        
        # 注销按钮
        logout_btn = QPushButton("注销")
        logout_btn.clicked.connect(self.logout)
        
        toolbar_layout.addWidget(user_label)
        toolbar_layout.addStretch()
        toolbar_layout.addWidget(logout_btn)
        toolbar.setLayout(toolbar_layout)
        
        # 将小部件添加到主布局
        main_layout.addWidget(toolbar)
        main_layout.addWidget(tab_widget)
        
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)
    
    def setup_classification_tab(self, tab):
        layout = QHBoxLayout()
        
        # 左侧面板 - 上传和绘制
        left_panel = QWidget()
        left_layout = QVBoxLayout()
        
        # 创建方法选择区域
        method_label = QLabel("选择输入方式:")
        method_label.setStyleSheet("font-weight: bold; font-size: 14pt; color: #333333; margin-top: 10px;")
        
        # 绘制区域
        draw_section = QWidget()
        draw_layout = QVBoxLayout()
        
        draw_header = QLabel("手绘输入:")
        draw_header.setStyleSheet("font-weight: bold; font-size: 12pt; color: #333333;")
        
        self.drawing_widget = DrawingWidget()
        
        draw_buttons = QHBoxLayout()
        clear_btn = QPushButton("清除")
        clear_btn.clicked.connect(self.drawing_widget.reset_canvas)
        
        classify_draw_btn = QPushButton("CNN识别")
        classify_draw_btn.clicked.connect(self.classify_drawn_digit_cnn)
        
        classify_draw_resnet_btn = QPushButton("ResNet识别")
        classify_draw_resnet_btn.clicked.connect(self.classify_drawn_digit_resnet)
        
        draw_buttons.addWidget(clear_btn)
        draw_buttons.addWidget(classify_draw_btn)
        draw_buttons.addWidget(classify_draw_resnet_btn)
        
        draw_layout.addWidget(draw_header)
        draw_layout.addWidget(self.drawing_widget)
        draw_layout.addLayout(draw_buttons)
        draw_section.setLayout(draw_layout)
        
        # 上传区域
        upload_section = QWidget()
        upload_layout = QVBoxLayout()
        
        upload_header = QLabel("图像上传:")
        upload_header.setStyleSheet("font-weight: bold; font-size: 12pt; color: #333333;")
        
        self.image_preview = QLabel()
        self.image_preview.setAlignment(Qt.AlignCenter)
        self.image_preview.setMinimumSize(350, 350)  # 增加预览区域大小
        self.image_preview.setStyleSheet("background-color: white; border: 1px solid #cccccc; color: #666666; font-size: 11pt;")
        self.image_preview.setText("未选择图像")
        
        upload_buttons = QHBoxLayout()
        browse_btn = QPushButton("浏览...")
        browse_btn.clicked.connect(self.browse_image)
        
        classify_upload_btn = QPushButton("CNN识别")
        classify_upload_btn.clicked.connect(self.classify_uploaded_image_cnn)
        
        classify_upload_resnet_btn = QPushButton("ResNet识别")
        classify_upload_resnet_btn.clicked.connect(self.classify_uploaded_image_resnet)
        
        upload_buttons.addWidget(browse_btn)
        upload_buttons.addWidget(classify_upload_btn)
        upload_buttons.addWidget(classify_upload_resnet_btn)
        
        upload_layout.addWidget(upload_header)
        upload_layout.addWidget(self.image_preview)
        upload_layout.addLayout(upload_buttons)
        upload_section.setLayout(upload_layout)
        
        # 将绘制和上传区域添加到左侧面板
        left_layout.addWidget(method_label)
        left_layout.addWidget(draw_section)
        left_layout.addWidget(upload_section)
        left_layout.addStretch()
        left_panel.setLayout(left_layout)
        
        # 右侧面板 - 分类结果
        right_panel = QWidget()
        right_layout = QVBoxLayout()
        
        result_label = QLabel("分类结果:")
        result_label.setStyleSheet("font-weight: bold; font-size: 12pt; color: #333333; margin-top: 10px;")
        
        self.result_widget = QWidget()
        self.result_widget.setStyleSheet("background-color: white; border: 1px solid #cccccc; border-radius: 4px; padding: 40px;")
        result_widget_layout = QVBoxLayout()
        
        self.prediction_label = QLabel("请上传或绘制一个手写数字进行识别")
        self.prediction_label.setAlignment(Qt.AlignCenter)
        self.prediction_label.setStyleSheet("font-size: 15px; color: #333333;")
        
        self.confidence_label = QLabel("")
        self.confidence_label.setAlignment(Qt.AlignCenter)
        self.confidence_label.setStyleSheet("font-size: 10px; color: #555555; margin: 5px 0;min-height: 50px;padding: 0; ")
        
        self.digit_label = QLabel()
        self.digit_label.setAlignment(Qt.AlignCenter)
        self.digit_label.setStyleSheet("font-size: 100px; font-weight: bold; margin: 5px 0; color: #4a86e8;min-height: 140px; padding: 0; ")
        
        # 添加留言建议区域
        feedback_label = QLabel("分类反馈:")
        feedback_label.setStyleSheet("margin-top: 20px; font-weight: bold; color: #333333;padding: 0; ")
        
        self.feedback_text = QTextEdit()
        self.feedback_text.setPlaceholderText("如果您认为分类结果不正确，请在此处提供反馈...")
        self.feedback_text.setMaximumHeight(150)
        
        submit_feedback_btn = QPushButton("提交反馈")
        submit_feedback_btn.setStyleSheet("margin-top: 5px;font-size: 6pt;font-weight: bold; color: #333333;")
        submit_feedback_btn.clicked.connect(self.submit_feedback)
        submit_feedback_btn.setMaximumWidth(150)
        
        result_widget_layout.addWidget(self.prediction_label)
        result_widget_layout.addWidget(self.digit_label)
        result_widget_layout.addWidget(self.confidence_label)
        result_widget_layout.addWidget(feedback_label)
        result_widget_layout.addWidget(self.feedback_text)
        result_widget_layout.addWidget(submit_feedback_btn, alignment=Qt.AlignRight)
        
        self.result_widget.setLayout(result_widget_layout)
        
        right_layout.addWidget(result_label)
        right_layout.addWidget(self.result_widget)
        right_layout.addStretch()
        right_panel.setLayout(right_layout)
        
        # 创建分隔器将左右面板分开
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([400, 400])
        
        layout.addWidget(splitter)
        tab.setLayout(layout)
    
    def setup_message_board_tab(self, tab):
        layout = QVBoxLayout()
        
        # 创建消息列表
        messages_layout = QVBoxLayout()
        messages_label = QLabel("留言板")
        messages_label.setStyleSheet("font-weight: bold; font-size: 14pt; color: #333333; margin-bottom: 10px;")
        
        # 创建消息滚动区域
        messages_scroll = QScrollArea()
        messages_scroll.setWidgetResizable(True)
        messages_content = QWidget()
        self.messages_layout = QVBoxLayout(messages_content)
        self.messages_layout.setSpacing(10)  # 增加消息之间的间距
        messages_scroll.setWidget(messages_content)
        messages_scroll.setMinimumHeight(400)  # 增加消息板高度
        
        # 添加留言按钮
        add_message_btn = QPushButton("发表新留言")
        add_message_btn.clicked.connect(self.show_add_message_dialog)
        
        messages_layout.addWidget(messages_label)
        messages_layout.addWidget(messages_scroll)
        messages_layout.addWidget(add_message_btn, alignment=Qt.AlignRight)
        
        layout.addLayout(messages_layout)
        tab.setLayout(layout)
        
        # 加载留言
        self.load_messages()

    def show_prediction_result(self, predictions, model_type, image_path=None):
        top_pred = predictions[0]
        # 设置顶部预测标签显示模型类型
        self.prediction_label.setText(f"{model_type}模型识别结果")  # 新增此行

        confidence = f"{model_type}模型识别结果:\n"  # 原有效果保留
        confidence += "\n".join([f"候选 {i + 1}: 数字{pred} ({prob:.1f}%)"
                                 for i, (pred, prob) in enumerate(predictions)])

        self.digit_label.setText(str(top_pred[0]))
        self.confidence_label.setText(confidence)  # 保留详细置信度信息

        """
        if image_path:
            self.db.add_prediction_record(
                user_id=self.user_info['id'],
                image_path=image_path,
                prediction=top_pred[0],
                confidence=top_pred[1],
                model_type=model_type.lower()
            )
        """
    def browse_image(self):
        file_dialog = QFileDialog()
        file_path, _ = file_dialog.getOpenFileName(self, "选择图像", "", "图像文件 (*.png *.jpg *.jpeg *.bmp)")
        
        if file_path:
            self.uploaded_image_path = file_path
            pixmap = QPixmap(file_path)

            # 缩放图像以适应预览区域，保持纵横比
            pixmap = pixmap.scaled(350, 350, Qt.KeepAspectRatio, Qt.SmoothTransformation)

            self.image_preview.setPixmap(pixmap)
            self.image_preview.setScaledContents(False)  # 不自动拉伸
            
            # 重置分类结果
            self.prediction_label.setText("请点击按钮进行分类")
            self.digit_label.setText("")
            self.confidence_label.setText("")
            self.feedback_text.clear()

    def classify_uploaded_image_cnn(self):
        if not self.uploaded_image_path:
            QMessageBox.warning(self, "错误", "请先选择一张图像")
            return

        try:
            # 直接传递文件路径
            predictions = self.model_handler.predict_cnn(self.uploaded_image_path)

            if predictions:
                # 保存到上传目录
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                new_filename = f"{self.user_info['username']}_{timestamp}.jpg"
                new_path = os.path.join(self.uploads_dir, new_filename)
                shutil.copy2(self.uploaded_image_path, new_path)

                self.show_prediction_result(predictions, "CNN", new_path)
            else:
                self.prediction_label.setText("分类失败")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"分类过程中出错: {str(e)}")
    
    def classify_uploaded_image_resnet(self):
        if not self.uploaded_image_path:
            QMessageBox.warning(self, "错误", "请先选择一张图像")
            return
        
        try:
            # 复制图像到上传目录，使用时间戳命名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            new_filename = f"{self.user_info['username']}_{timestamp}.jpg"
            new_path = os.path.join(self.uploads_dir, new_filename)
            
            shutil.copy2(self.uploaded_image_path, new_path)
            
            # 使用ResNet模型分类图像
            predictions = self.model_handler.predict_resnet(new_path)
            self.update_result_display(predictions, new_path, "ResNet")
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"分类过程中出错: {str(e)}")
    
    # 兼容旧代码的方法
    def classify_uploaded_image(self):
        """兼容旧代码的方法，默认使用CNN模型识别"""
        self.classify_uploaded_image_cnn()

    def classify_drawn_digit_cnn(self):
        try:
            # 获取PIL图像
            pil_image = self.drawing_widget.get_pil_image()

            # 执行预测
            predictions = self.model_handler.predict_cnn(pil_image)

            # 显示结果
            if predictions:
                self.show_prediction_result(predictions, "CNN")
            else:
                self.prediction_label.setText("分类失败")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"分类过程中出错: {str(e)}")
            print(f"DEBUG - 错误信息: {e}")

    def classify_drawn_digit_resnet(self):
        try:
            # 保存绘制的图像
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{self.user_info['username']}_drawn_{timestamp}.jpg"
            image_path = os.path.join(self.uploads_dir, filename)
            
            image = self.drawing_widget.get_image()
            image.save(image_path)
            
            # 转换为PIL图像
            from PIL import Image
            pil_image = Image.open(image_path)
            
            # 使用ResNet模型预测
            predictions = self.model_handler.predict_from_pil_image_resnet(pil_image)
            self.update_result_display(predictions, image_path, "ResNet")
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"分类过程中出错: {str(e)}")
    
    # 兼容旧代码的方法
    def classify_drawn_digit(self):
        """兼容旧代码的方法，默认使用CNN模型识别"""
        self.classify_drawn_digit_cnn()
    
    def update_result_display(self, predictions, image_path, model_type="CNN"):
        if not predictions:
            self.prediction_label.setText("分类失败")
            self.digit_label.setText("")
            self.confidence_label.setText("")
            return
        
        # 显示前三个预测结果
        self.prediction_results = predictions
        top_prediction = predictions[0]
        digit, confidence = top_prediction
        
        self.prediction_label.setText(f"{model_type}模型预测结果:")
        self.digit_label.setText(f"{digit}")
        
        # 显示前三个预测结果和置信度
        confidence_text = "置信度:\n"
        for i, (digit, conf) in enumerate(predictions[:3]):
            confidence_text += f"数字 {digit}: {conf:.2f}%"
            if i < 2:
                confidence_text += "\n"
        
        self.confidence_label.setText(confidence_text)
        self.uploaded_image_path = image_path
    
    def submit_feedback(self):
        if not self.uploaded_image_path or not self.prediction_results:
            QMessageBox.warning(self, "提交失败", "请先进行图像分类")
            return
        
        feedback = self.feedback_text.toPlainText().strip()
        if not feedback:
            QMessageBox.warning(self, "提交失败", "请输入反馈内容")
            return
        
        # 获取预测结果
        top_digit, top_confidence = self.prediction_results[0]
        
        # 保存到数据库
        message_id = self.db.add_message(
            self.user_info['id'],
            feedback,
            self.uploaded_image_path,
            top_digit,
            top_confidence
        )
        
        if message_id:
            QMessageBox.information(self, "提交成功", "您的反馈已成功提交")
            self.feedback_text.clear()
            
            # 刷新留言板
            self.load_messages()
        else:
            QMessageBox.warning(self, "提交失败", "保存反馈时出错")
    
    def show_add_message_dialog(self):
        # 创建一个简单的对话框来添加新留言
        message = self.feedback_text.toPlainText().strip()
        if not message:
            message_dialog = QMessageBox()
            message_dialog.setWindowTitle("新留言")
            message_dialog.setText("请输入留言内容:")
            
            text_edit = QTextEdit()
            text_edit.setPlaceholderText("在此输入留言内容...")
            
            # 向对话框添加文本编辑控件
            layout = message_dialog.layout()
            layout.addWidget(text_edit, 1, 0, 1, layout.columnCount())
            
            # 添加按钮
            message_dialog.addButton("提交", QMessageBox.AcceptRole)
            message_dialog.addButton("取消", QMessageBox.RejectRole)
            
            result = message_dialog.exec_()
            
            if result == 0:  # 接受
                message = text_edit.toPlainText().strip()
                if message:
                    # 将消息添加到数据库
                    message_id = self.db.add_message(self.user_info['id'], message)
                    if message_id:
                        QMessageBox.information(self, "提交成功", "您的留言已提交")
                        self.load_messages()
                    else:
                        QMessageBox.warning(self, "提交失败", "保存留言时出错")
        else:
            # 使用已有的反馈内容
            result = QMessageBox.question(self, "使用反馈", "是否使用当前反馈内容作为留言?", 
                                          QMessageBox.Yes | QMessageBox.No)
            if result == QMessageBox.Yes:
                message_id = self.db.add_message(self.user_info['id'], message)
                if message_id:
                    QMessageBox.information(self, "提交成功", "您的留言已提交")
                    self.feedback_text.clear()
                    self.load_messages()
                else:
                    QMessageBox.warning(self, "提交失败", "保存留言时出错")
    
    def load_messages(self):
        """从数据库加载留言"""
        messages = self.db.get_all_messages()
        
        # 清除当前所有留言
        for i in reversed(range(self.messages_layout.count())):
            item = self.messages_layout.itemAt(i)
            if item.widget():
                item.widget().deleteLater()
        
        # 添加留言
        for message in messages:
            message_frame = QFrame()
            message_frame.setFrameShape(QFrame.StyledPanel)
            message_frame.setStyleSheet("""
                QFrame {
                    background-color: white;
                    border: 1px solid #ddd;
                    border-radius: 5px;
                    padding: 5px;
                }
                QLabel {
                    color: #333333;
                }
            """)
            
            message_layout = QVBoxLayout(message_frame)
            
            # 用户名和时间
            header_layout = QHBoxLayout()
            username_label = QLabel(f"<b>{message['username']}</b>")
            username_label.setStyleSheet("color: #4a86e8; font-size: 11pt;")
            
            time_label = QLabel(message['timestamp'])
            time_label.setAlignment(Qt.AlignRight)
            time_label.setStyleSheet("color: #888888; font-size: 10pt;")
            
            header_layout.addWidget(username_label)
            header_layout.addWidget(time_label)
            
            # 消息内容
            content_label = QLabel(message['content'])
            content_label.setWordWrap(True)
            content_label.setStyleSheet("color: #333333; margin: 8px 0; font-size: 11pt;")
            
            # 如果有回复，添加回复信息
            replies_layout = QVBoxLayout()
            if message['reply']:
                reply_frame = QFrame()
                reply_frame.setStyleSheet("""
                    background-color: #f0f8ff;
                    border-radius: 4px;
                    padding: 5px;
                    margin-left: 20px;
                """)
                
                reply_layout = QVBoxLayout(reply_frame)
                
                reply_header = QLabel("<b>管理员回复:</b>")
                reply_header.setStyleSheet("color: #4a86e8; font-size: 10pt;")
                
                reply_content = QLabel(message['reply'])
                reply_content.setWordWrap(True)
                reply_content.setStyleSheet("color: #333333; font-size: 11pt;")
                
                reply_layout.addWidget(reply_header)
                reply_layout.addWidget(reply_content)
                
                replies_layout.addWidget(reply_frame)
            
            message_layout.addLayout(header_layout)
            message_layout.addWidget(content_label)
            message_layout.addLayout(replies_layout)
            
            self.messages_layout.addWidget(message_frame)
        
        # 添加一个弹性空间
        self.messages_layout.addStretch()
    
    def add_reply(self, message_id):
        """添加对消息的回复"""
        reply_text = self.sender().parent().findChild(QTextEdit).toPlainText().strip()
        
        if not reply_text:
            QMessageBox.warning(self, "错误", "回复内容不能为空")
            return
        
        success = self.db.add_reply(message_id, self.user_info['id'], reply_text)
        
        if success:
            QMessageBox.information(self, "成功", "回复已添加")
            self.load_messages()  # 刷新留言板
        else:
            QMessageBox.warning(self, "错误", "添加回复失败")
    
    def logout(self):
        self.logout_signal.emit()
        self.close()
