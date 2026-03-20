"""
图像比较器模块
实现多种相似度比较算法
"""

import numpy as np
from typing import List, Tuple, Dict
from .hasher import ImageHasher
from collections import defaultdict


class ImageComparator:
    """图像比较器 - 检测重复/相似照片"""
    
    def __init__(self, threshold: float = 0.85, hash_threshold: int = 5):
        """
        初始化比较器
        
        Args:
            threshold: 相似度阈值 (0-1)，超过此值认为是重复
            hash_threshold: 哈希距离阈值，小于此值认为是相似
        """
        self.threshold = threshold
        self.hash_threshold = hash_threshold
        self.hasher = ImageHasher()
    
    def find_duplicates_by_hash(self, image_paths: List[str]) -> List[List[str]]:
        """
        使用哈希算法查找重复照片
        
        Args:
            image_paths: 图片路径列表
            
        Returns:
            重复照片组列表，每组包含相似的照片路径
        """
        # 计算所有图片的哈希
        hash_map = defaultdict(list)
        
        print(f"正在计算 {len(image_paths)} 张图片的哈希...")
        for path in image_paths:
            hash_str = self.hasher.compute_phash(path)
            if hash_str:
                hash_map[hash_str].append(path)
        
        # 找出哈希相同的组
        duplicates = [paths for paths in hash_map.values() if len(paths) > 1]
        
        print(f"找到 {len(duplicates)} 组完全相同的照片")
        return duplicates
    
    def find_similar_by_distance(self, image_paths: List[str]) -> List[List[Dict]]:
        """
        使用哈希距离查找相似照片（处理轻微修改）
        
        Returns:
            相似照片组，每组包含路径和相似度信息
        """
        # 计算所有哈希
        hashes = {}
        for path in image_paths:
            hash_str = self.hasher.compute_phash(path)
            if hash_str:
                hashes[path] = hash_str
        
        # 比较所有图片对
        similar_groups = []
        processed = set()
        
        print(f"正在比较 {len(hashes)} 张图片的相似度...")
        
        for path1 in hashes:
            if path1 in processed:
                continue
            
            group = [{'path': path1, 'similarity': 1.0}]
            processed.add(path1)
            
            for path2 in hashes:
                if path2 in processed or path1 == path2:
                    continue
                
                distance = self.hasher.hash_distance(hashes[path1], hashes[path2])
                
                # 汉明距离越小越相似
                if distance <= self.hash_threshold:
                    similarity = max(0, 1 - distance / self.hash_threshold)
                    group.append({'path': path2, 'similarity': similarity})
                    processed.add(path2)
            
            if len(group) > 1:
                similar_groups.append(group)
        
        print(f"找到 {len(similar_groups)} 组相似照片")
        return similar_groups
    
    def find_similar_by_ssim(self, image_paths: List[str]) -> List[List[Dict]]:
        """
        使用SSIM算法查找相似照片（更精确但较慢）
        """
        similar_groups = []
        processed = set()
        
        print(f"使用SSIM算法比较 {len(image_paths)} 张图片...")
        
        for i, path1 in enumerate(image_paths):
            if path1 in processed:
                continue
            
            group = [{'path': path1, 'similarity': 1.0}]
            processed.add(path1)
            
            for path2 in image_paths[i+1:]:
                if path2 in processed:
                    continue
                
                ssim_score = self.hasher.compute_ssim(path1, path2)
                
                if ssim_score >= self.threshold:
                    group.append({'path': path2, 'similarity': ssim_score})
                    processed.add(path2)
            
            if len(group) > 1:
                similar_groups.append(group)
        
        print(f"找到 {len(similar_groups)} 组相似照片")
        return similar_groups
    
    def find_duplicates_combined(self, image_paths: List[str]) -> Dict:
        """
        综合多种算法查找重复/相似照片
        
        Returns:
            包含不同类别重复照片的字典
        """
        results = {
            'exact_duplicates': [],
            'similar_photos': [],
            'stats': {}
        }
        
        # 1. 查找完全相同的照片
        results['exact_duplicates'] = self.find_duplicates_by_hash(image_paths)
        
        # 2. 查找相似照片（排除已找到的完全重复）
        exact_paths = set()
        for group in results['exact_duplicates']:
            exact_paths.update(group)
        
        remaining_paths = [p for p in image_paths if p not in exact_paths]
        
        if remaining_paths:
            results['similar_photos'] = self.find_similar_by_distance(remaining_paths)
        
        # 统计
        results['stats'] = {
            'total_scanned': len(image_paths),
            'exact_duplicate_groups': len(results['exact_duplicates']),
            'similar_photo_groups': len(results['similar_photos']),
            'total_duplicates': sum(len(g) for g in results['exact_duplicates']),
            'total_similar': sum(len(g) for g in results['similar_photos'])
        }
        
        return results
    
    def calculate_space_savings(self, duplicate_groups: List[List[str]]) -> int:
        """
        计算可以节省的空间（字节）
        """
        import os
        total_savings = 0
        
        for group in duplicate_groups:
            # 保留第一个，删除其余的
            for path in group[1:]:
                try:
                    total_savings += os.path.getsize(path)
                except:
                    pass
        
        return total_savings
    
    def format_size(self, size_bytes: int) -> str:
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.2f} TB"
