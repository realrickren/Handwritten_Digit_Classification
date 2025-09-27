import os
import torch
import torch.nn as nn
from torchvision import transforms
from PIL import Image
import numpy as np
from PIL import ImageOps, Image

# CNN模型定义
class CNN(nn.Module):
    def __init__(self):
        super(CNN, self).__init__()
        # 第一层卷积块：卷积 + BatchNorm + ReLU + 最大池化
        self.conv1 = nn.Sequential(
            nn.Conv2d(1, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.MaxPool2d(2)  # 输出尺寸：28x28 -> 14x14
        )
        # 第二层卷积块
        self.conv2 = nn.Sequential(
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(),
            nn.MaxPool2d(2)  # 输出尺寸：14x14 -> 7x7
        )
        # 第三层卷积块（不池化）
        self.conv3 = nn.Sequential(
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU()
        )
        # 全连接层部分
        self.fc = nn.Sequential(
            nn.Dropout(0.5),
            nn.Linear(128 * 7 * 7, 256),
            nn.ReLU(),
            nn.Linear(256, 10)  # 输出10个类别
        )

    def forward(self, x):
        x = self.conv1(x)
        x = self.conv2(x)
        x = self.conv3(x)
        # 将特征图展平为一维向量
        x = x.view(x.size(0), -1)
        x = self.fc(x)
        return x

# ResNet基础块
class BasicBlock(nn.Module):
    expansion = 1
    
    def __init__(self, in_channels, out_channels, stride=1):
        super(BasicBlock, self).__init__()
        self.conv1 = nn.Conv2d(in_channels, out_channels, kernel_size=3, stride=stride, padding=1, bias=False)
        self.bn1 = nn.BatchNorm2d(out_channels)
        self.relu = nn.ReLU(inplace=True)
        self.conv2 = nn.Conv2d(out_channels, out_channels, kernel_size=3, stride=1, padding=1, bias=False)
        self.bn2 = nn.BatchNorm2d(out_channels)
        
        # 如果输入和输出尺寸不同，需要跳跃连接
        self.shortcut = nn.Sequential()
        if stride != 1 or in_channels != out_channels:
            self.shortcut = nn.Sequential(
                nn.Conv2d(in_channels, out_channels, kernel_size=1, stride=stride, bias=False),
                nn.BatchNorm2d(out_channels)
            )
    
    def forward(self, x):
        residual = x
        
        out = self.conv1(x)
        out = self.bn1(out)
        out = self.relu(out)
        
        out = self.conv2(out)
        out = self.bn2(out)
        
        out += self.shortcut(residual)  # 添加残差连接
        out = self.relu(out)
        
        return out

# ResNet模型定义
class ResNet(nn.Module):
    def __init__(self, block, num_blocks, num_classes=10):
        super(ResNet, self).__init__()
        self.in_channels = 16
        
        # 第一层卷积，输入是灰度图像，通道为1
        self.conv1 = nn.Conv2d(1, 16, kernel_size=3, stride=1, padding=1, bias=False)
        self.bn1 = nn.BatchNorm2d(16)
        self.relu = nn.ReLU(inplace=True)
        
        # 构建ResNet的四个层
        self.layer1 = self._make_layer(block, 16, num_blocks[0], stride=1)
        self.layer2 = self._make_layer(block, 32, num_blocks[1], stride=2)
        self.layer3 = self._make_layer(block, 64, num_blocks[2], stride=2)
        self.layer4 = self._make_layer(block, 128, num_blocks[3], stride=2)
        
        # 全连接层，输出类别数为10
        self.avg_pool = nn.AdaptiveAvgPool2d((1, 1))
        self.fc = nn.Linear(128 * block.expansion, num_classes)
    
    def _make_layer(self, block, out_channels, num_blocks, stride):
        # 构建包含多个残差块的层
        strides = [stride] + [1] * (num_blocks - 1)
        layers = []
        for stride in strides:
            layers.append(block(self.in_channels, out_channels, stride))
            self.in_channels = out_channels * block.expansion
        return nn.Sequential(*layers)
    
    def forward(self, x):
        x = self.conv1(x)
        x = self.bn1(x)
        x = self.relu(x)
        
        x = self.layer1(x)
        x = self.layer2(x)
        x = self.layer3(x)
        x = self.layer4(x)
        
        x = self.avg_pool(x)
        x = x.view(x.size(0), -1)
        x = self.fc(x)
        
        return x

# 创建ResNet-18结构
def ResNet18():
    return ResNet(BasicBlock, [2, 2, 2, 2])

class ModelHandler:
    def __init__(self, cnn_model_path="mnist_cnn.pth", resnet_model_path="mnist_resnet.pth"):
        self.cnn_model_path = cnn_model_path
        self.resnet_model_path = resnet_model_path
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.cnn_model = None
        self.resnet_model = None
        self.initialize_models()
    
    def initialize_models(self):
        """Initialize and load both models"""
        # 初始化CNN模型
        self.cnn_model = CNN().to(self.device)
        try:
            self.cnn_model.load_state_dict(torch.load(self.cnn_model_path, map_location=self.device))
            self.cnn_model.eval()
            print(f"CNN Model loaded successfully from {self.cnn_model_path}")
        except Exception as e:
            print(f"Error loading CNN model: {e}")
            
        # 初始化ResNet模型
        self.resnet_model = ResNet18().to(self.device)
        try:
            self.resnet_model.load_state_dict(torch.load(self.resnet_model_path, map_location=self.device))
            self.resnet_model.eval()
            print(f"ResNet Model loaded successfully from {self.resnet_model_path}")
        except Exception as e:
            print(f"Error loading ResNet model: {e}")

    def preprocess_image(self, input_data):
        """支持多种输入类型的预处理"""
        transform = transforms.Compose([
            transforms.Grayscale(),
            transforms.Resize((28, 28)),
            transforms.ToTensor(),
            transforms.Normalize((0.1307,), (0.3081,))
        ])

        try:
            # 处理文件路径
            if isinstance(input_data, str):
                image = Image.open(input_data)
            # 处理PIL图像
            elif isinstance(input_data, Image.Image):
                image = input_data
            # 处理numpy数组
            elif isinstance(input_data, np.ndarray):
                image = Image.fromarray(input_data.astype('uint8'))
            # 处理QImage
            elif isinstance(input_data, QImage):
                image = Image.fromqimage(input_data)
            else:
                raise ValueError("不支持的输入类型")

            return transform(image).unsqueeze(0).to(self.device)  # 增加batch维度
        except Exception as e:
            print(f"预处理错误: {e}")
            return None

    def predict_cnn(self, input_data):
        """统一输入处理"""
        if self.cnn_model is None:
            return None

        try:
            # 统一预处理
            image_tensor = self.preprocess_image(input_data)
            if image_tensor is None:
                return None

            with torch.no_grad():
                outputs = self.cnn_model(image_tensor)
                probabilities = torch.nn.functional.softmax(outputs, dim=1)[0]
                top_probs, top_preds = torch.topk(probabilities, 3)
                return [(int(pred.item()), float(prob.item()) * 100)
                        for pred, prob in zip(top_preds, top_probs)]
        except Exception as e:
            print(f"CNN预测错误: {e}")
            return None

    def predict_from_pil_image_cnn(self, pil_image):
        """使用CNN模型从PIL图像预测数字"""
        if self.cnn_model is None:
            return None

        transform_image = transforms.Compose([
            transforms.Grayscale(),
            transforms.Resize((28, 28)),
            transforms.ToTensor(),
            transforms.Normalize((0.1307,), (0.3081,))
        ])

        try:
            image_tensor = transform_image(pil_image).unsqueeze(0).to(self.device)

            with torch.no_grad():
                outputs = self.cnn_model(image_tensor)  # 直接调用模型实例
                probabilities = torch.nn.functional.softmax(outputs, dim=1)[0]

                top_probs, top_preds = torch.topk(probabilities, 3)
                top_results = [(int(pred.item()), float(prob.item()) * 100) for pred, prob in zip(top_preds, top_probs)]

                return top_results
        except Exception as e:
            print(f"Error predicting from PIL image: {e}")
            return None
    
    def predict_resnet(self, image_path):
        """使用ResNet模型预测图像中的数字并返回预测结果和置信度"""
        if self.resnet_model is None:
            return None
        
        image_tensor = self.preprocess_image(image_path)
        if image_tensor is None:
            return None
        
        with torch.no_grad():
            outputs = self.resnet_model(image_tensor)
            probabilities = torch.nn.functional.softmax(outputs, dim=1)[0]
            
            # Return top 3 predictions with confidence
            top_probs, top_preds = torch.topk(probabilities, 3)
            top_results = [(int(pred.item()), float(prob.item()) * 100) for pred, prob in zip(top_preds, top_probs)]
            
            return top_results
    
    # 兼容旧代码的方法
    def predict(self, image_path):
        """兼容旧代码的方法，默认使用CNN模型进行预测"""
        return self.predict_cnn(image_path)
    
    def predict_from_pil_image_cnn(self, pil_image):
        """使用CNN模型从PIL图像预测数字并返回预测结果和置信度"""
        if self.cnn_model is None:
            return None
        
        transform_image = transforms.Compose([
            transforms.Grayscale(),  # 转为灰度图
            transforms.Resize((28, 28)),  # 调整大小为28x28
            transforms.ToTensor(),
            transforms.Normalize((0.1307,), (0.3081,))
        ])
        
        try:
            image_tensor = transform_image(pil_image).unsqueeze(0)  # 增加batch维度
            image_tensor = image_tensor.to(self.device)
            
            with torch.no_grad():
                outputs = self.cnn_model(image_tensor)
                probabilities = torch.nn.functional.softmax(outputs, dim=1)[0]
                
                # Return top 3 predictions with confidence
                top_probs, top_preds = torch.topk(probabilities, 3)
                top_results = [(int(pred.item()), float(prob.item()) * 100) for pred, prob in zip(top_preds, top_probs)]
                
                return top_results
        except Exception as e:
            print(f"Error predicting from PIL image: {e}")
            return None
    
    def predict_from_pil_image_resnet(self, pil_image):
        """使用ResNet模型从PIL图像预测数字并返回预测结果和置信度"""
        if self.resnet_model is None:
            return None
        
        transform_image = transforms.Compose([
            transforms.Grayscale(),  # 转为灰度图
            transforms.Resize((28, 28)),  # 调整大小为28x28
            transforms.ToTensor(),
            transforms.Normalize((0.1307,), (0.3081,))
        ])
        
        try:
            image_tensor = transform_image(pil_image).unsqueeze(0)  # 增加batch维度
            image_tensor = image_tensor.to(self.device)
            
            with torch.no_grad():
                outputs = self.resnet_model(image_tensor)
                probabilities = torch.nn.functional.softmax(outputs, dim=1)[0]
                
                # Return top 3 predictions with confidence
                top_probs, top_preds = torch.topk(probabilities, 3)
                top_results = [(int(pred.item()), float(prob.item()) * 100) for pred, prob in zip(top_preds, top_probs)]
                
                return top_results
        except Exception as e:
            print(f"Error predicting from PIL image: {e}")
            return None
    
    # 兼容旧代码的方法
    def predict_from_pil_image(self, pil_image):
        """兼容旧代码的方法，默认使用CNN模型进行预测"""
        return self.predict_from_pil_image_cnn(pil_image)
