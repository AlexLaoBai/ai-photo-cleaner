"""
图像哈希算法模块
实现多种图像感知哈希算法
"""

import numpy as np
from PIL import Image
import imagehash
import cv2
from typing import Union, List
import os


class ImageHasher:
    """图像哈希计算器"""
    
    def __init__(self, hash_size: int = 8):
        """
        初始化哈希器
        
        Args:
            hash_size: 哈希矩阵大小，默认8x8
        """
        self.hash_size = hash_size
    
    def compute_phash(self, image_path: str) -> str:
        """
        计算感知哈希 (Perceptual Hash)
        
        Args:
            image_path: 图片路径
            
        Returns:
            32位十六进制哈希字符串
        """
        try:
            img = Image.open(image_path)
            hash_str = str(imagehash.phash(img, hash_size=self.hash_size))
            return hash_str
        except Exception as e:
            print(f"计算pHash失败 {image_path}: {e}")
            return None
    
    def compute_ahash(self, image_path: str) -> str:
        """
        计算平均哈希 (Average Hash)
        """
        try:
            img = Image.open(image_path)
            hash_str = str(imagehash.average_hash(img, hash_size=self.hash_size))
            return hash_str
        except Exception as e:
            print(f"计算aHash失败 {image_path}: {e}")
            return None
    
    def compute_dhash(self, image_path: str) -> str:
        """
        计算差异哈希 (Difference Hash)
        """
        try:
            img = Image.open(image_path)
            hash_str = str(imagehash.dhash(img, hash_size=self.hash_size))
            return hash_str
        except Exception as e:
            print(f"计算dHash失败 {image_path}: {e}")
            return None
    
    def compute_whash(self, image_path: str) -> str:
        """
        计算小波哈希 (Wavelet Hash)
        """
        try:
            img = Image.open(image_path)
            hash_str = str(imagehash.whash(img, hash_size=self.hash_size))
            return hash_str
        except Exception as e:
            print(f"计算wHash失败 {image_path}: {e}")
            return None
    
    def compute_all_hashes(self, image_path: str) -> dict:
        """
        计算所有类型的哈希
        
        Returns:
            包含所有哈希值的字典
        """
        return {
            'phash': self.compute_phash(image_path),
            'ahash': self.compute_ahash(image_path),
            'dhash': self.compute_dhash(image_path),
            'whash': self.compute_whash(image_path)
        }
    
    def hash_distance(self, hash1: str, hash2: str) -> int:
        """
        计算两个哈希之间的汉明距离
        
        Args:
            hash1: 第一个哈希字符串
            hash2: 第二个哈希字符串
            
        Returns:
            汉明距离（0表示完全相同）
        """
        if hash1 is None or hash2 is None:
            return 100
        return imagehash.hex_to_hash(hash1) - imagehash.hex_to_hash(hash2)
    
    def compute_ssim(self, image_path1: str, image_path2: str) -> float:
        """
        计算结构相似性指数 (SSIM)
        
        Returns:
            相似度分数 (0-1, 1表示完全相同)
        """
        try:
            img1 = cv2.imread(image_path1)
            img2 = cv2.imread(image_path2)
            
            if img1 is None or img2 is None:
                return 0.0
            
            # 调整大小到相同尺寸
            img1 = cv2.resize(img1, (256, 256))
            img2 = cv2.resize(img2, (256, 256))
            
            # 转换为灰度图
            gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
            gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
            
            # 计算SSIM
            C1 = (0.01 * 255) ** 2
            C2 = (0.03 * 255) ** 2
            
            mu1 = cv2.GaussianBlur(gray1.astype(float), (11, 11), 1.5)
            mu2 = cv2.GaussianBlur(gray2.astype(float), (11, 11), 1.5)
            
            mu1_sq = mu1 ** 2
            mu2_sq = mu2 ** 2
            mu1_mu2 = mu1 * mu2
            
            sigma1_sq = cv2.GaussianBlur(gray1.astype(float) ** 2, (11, 11), 1.5) - mu1_sq
            sigma2_sq = cv2.GaussianBlur(gray2.astype(float) ** 2, (11, 11), 1.5) - mu2_sq
            sigma12 = cv2.GaussianBlur(gray1.astype(float) * gray2.astype(float), (11, 11), 1.5) - mu1_mu2
            
            ssim_map = ((2 * mu1_mu2 + C1) * (2 * sigma12 + C2)) / \
                       ((mu1_sq + mu2_sq + C1) * (sigma1_sq + sigma2_sq + C2))
            
            return float(np.mean(ssim_map))
        except Exception as e:
            print(f"计算SSIM失败: {e}")
            return 0.0
    
    def get_image_features(self, image_path: str) -> np.ndarray:
        """
        提取图像特征向量（简化版，使用颜色直方图）
        用于深度学习特征提取的替代方案
        """
        try:
            img = cv2.imread(image_path)
            if img is None:
                return None
            
            # 调整大小
            img = cv2.resize(img, (128, 128))
            
            # 计算颜色直方图
            hist_b = cv2.calcHist([img], [0], None, [32], [0, 256])
            hist_g = cv2.calcHist([img], [1], None, [32], [0, 256])
            hist_r = cv2.calcHist([img], [2], None, [32], [0, 256])
            
            # 归一化
            hist_b = cv2.normalize(hist_b, hist_b).flatten()
            hist_g = cv2.normalize(hist_g, hist_g).flatten()
            hist_r = cv2.normalize(hist_r, hist_r).flatten()
            
            return np.concatenate([hist_b, hist_g, hist_r])
        except Exception as e:
            print(f"提取图像特征失败 {image_path}: {e}")
            return None
