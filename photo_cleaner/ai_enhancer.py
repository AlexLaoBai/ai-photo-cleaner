"""
AI 增强模块
使用深度学习模型进行高级图像相似度检测
"""

import numpy as np
from PIL import Image
from typing import List, Tuple, Optional
import os


class AIEnhancer:
    """
    AI 增强的照片检测器
    
    使用预训练的深度学习模型提取图像特征，
    实现更精准的相似度检测
    """
    
    def __init__(self, model_name: str = "resnet18"):
        """
        初始化 AI 增强器
        
        Args:
            model_name: 使用的模型名称
        """
        self.model_name = model_name
        self.model = None
        self.device = None
        self._lazy_load()
    
    def _lazy_load(self):
        """延迟加载模型（首次使用时加载）"""
        try:
            import torch
            import torchvision.models as models
            import torchvision.transforms as transforms
            
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            
            if self.model_name == "resnet18":
                model = models.resnet18(pretrained=True)
            elif self.model_name == "resnet50":
                model = models.resnet50(pretrained=True)
            else:
                model = models.resnet18(pretrained=True)
            
            # 移除最后的分类层，获取特征向量
            self.model = torch.nn.Sequential(*list(model.children())[:-1])
            self.model.eval()
            self.model.to(self.device)
            
            self.transform = transforms.Compose([
                transforms.Resize(256),
                transforms.CenterCrop(224),
                transforms.ToTensor(),
                transforms.Normalize(
                    mean=[0.485, 0.456, 0.406],
                    std=[0.229, 0.224, 0.225]
                )
            ])
            
            self.initialized = True
            
        except ImportError:
            print("⚠️ PyTorch 未安装，AI 增强功能不可用")
            print("💡 运行: pip install torch torchvision")
            self.initialized = False
        except Exception as e:
            print(f"⚠️ 模型加载失败: {e}")
            self.initialized = False
    
    def extract_features(self, image_path: str) -> Optional[np.ndarray]:
        """
        提取图像特征向量
        
        Args:
            image_path: 图片路径
            
        Returns:
            512维特征向量（ResNet18）
        """
        if not self.initialized:
            return None
        
        try:
            import torch
            
            img = Image.open(image_path).convert('RGB')
            img_tensor = self.transform(img).unsqueeze(0).to(self.device)
            
            with torch.no_grad():
                features = self.model(img_tensor)
            
            return features.squeeze().cpu().numpy()
            
        except Exception as e:
            print(f"特征提取失败 {image_path}: {e}")
            return None
    
    def compute_similarity(self, features1: np.ndarray, features2: np.ndarray) -> float:
        """
        计算两个特征向量的余弦相似度
        
        Args:
            features1: 第一个特征向量
            features2: 第二个特征向量
            
        Returns:
            相似度分数 (0-1)
        """
        dot_product = np.dot(features1, features2)
        norm1 = np.linalg.norm(features1)
        norm2 = np.linalg.norm(features2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return float(dot_product / (norm1 * norm2))
    
    def find_similar_with_ai(self, image_paths: List[str], 
                            threshold: float = 0.95) -> List[List[Tuple[str, float]]]:
        """
        使用 AI 模型查找相似照片
        
        Args:
            image_paths: 图片路径列表
            threshold: 相似度阈值
            
        Returns:
            相似照片组列表
        """
        if not self.initialized:
            print("⚠️ AI 模型未初始化")
            return []
        
        print(f"🧠 使用 AI 模型分析 {len(image_paths)} 张图片...")
        
        # 提取所有特征
        features_map = {}
        for path in image_paths:
            features = self.extract_features(path)
            if features is not None:
                features_map[path] = features
        
        # 比较相似度
        similar_groups = []
        processed = set()
        
        for path1 in features_map:
            if path1 in processed:
                continue
            
            group = [(path1, 1.0)]
            processed.add(path1)
            
            for path2 in features_map:
                if path2 in processed or path1 == path2:
                    continue
                
                sim = self.compute_similarity(features_map[path1], features_map[path2])
                
                if sim >= threshold:
                    group.append((path2, sim))
                    processed.add(path2)
            
            if len(group) > 1:
                similar_groups.append(group)
        
        return similar_groups


# 便捷函数
def quick_ai_check(image_paths: List[str]) -> dict:
    """
    快速 AI 检查
    
    Args:
        image_paths: 图片路径列表
        
    Returns:
        检查结果字典
    """
    enhancer = AIEnhancer()
    
    results = {
        'total_images': len(image_paths),
        'ai_available': enhancer.initialized,
        'similar_groups': []
    }
    
    if enhancer.initialized:
        results['similar_groups'] = enhancer.find_similar_with_ai(image_paths)
    
    return results
