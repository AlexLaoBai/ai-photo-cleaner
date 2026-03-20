"""
照片清理器模块
整合所有功能，提供完整的清理工作流
"""

import os
import shutil
from typing import List, Dict, Optional
from pathlib import Path
from .hasher import ImageHasher
from .comparator import ImageComparator
import send2trash
import json
from datetime import datetime


class PhotoCleaner:
    """AI 照片清理器"""
    
    SUPPORTED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.heic', '.webp', '.bmp', '.tiff', '.gif'}
    
    def __init__(self, config: Optional[Dict] = None):
        """
        初始化清理器
        
        Args:
            config: 配置字典
        """
        self.config = config or {}
        
        # 从配置中读取参数
        self.threshold = self.config.get('detection', {}).get('threshold', 0.85)
        self.hash_threshold = self.config.get('detection', {}).get('hash_threshold', 5)
        self.move_to_trash = self.config.get('cleanup', {}).get('move_to_trash', True)
        self.backup = self.config.get('cleanup', {}).get('backup_before_delete', True)
        
        # 初始化组件
        self.comparator = ImageComparator(
            threshold=self.threshold,
            hash_threshold=self.hash_threshold
        )
        
        # 扫描结果缓存
        self.last_scan_results = None
    
    def is_image_file(self, file_path: str) -> bool:
        """检查文件是否为支持的图片格式"""
        ext = Path(file_path).suffix.lower()
        return ext in self.SUPPORTED_EXTENSIONS
    
    def scan_directory(self, directory: str, recursive: bool = True) -> Dict:
        """
        扫描目录查找重复照片
        
        Args:
            directory: 要扫描的目录路径
            recursive: 是否递归扫描子目录
            
        Returns:
            扫描结果字典
        """
        print(f"📂 扫描目录: {directory}")
        
        # 收集所有图片文件
        image_paths = []
        
        if recursive:
            for root, dirs, files in os.walk(directory):
                for file in files:
                    file_path = os.path.join(root, file)
                    if self.is_image_file(file_path):
                        image_paths.append(file_path)
        else:
            for file in os.listdir(directory):
                file_path = os.path.join(directory, file)
                if os.path.isfile(file_path) and self.is_image_file(file_path):
                    image_paths.append(file_path)
        
        print(f"找到 {len(image_paths)} 张图片")
        
        if len(image_paths) < 2:
            print("⚠️ 图片数量不足，无法检测重复")
            return {'error': 'Not enough images', 'images': image_paths}
        
        # 执行重复检测
        results = self.comparator.find_duplicates_combined(image_paths)
        
        # 添加扫描信息
        results['scan_info'] = {
            'directory': directory,
            'timestamp': datetime.now().isoformat(),
            'recursive': recursive
        }
        
        # 缓存结果
        self.last_scan_results = results
        
        return results
    
    def preview_duplicates(self, results: Dict) -> None:
        """
        预览重复照片组
        
        Args:
            results: scan_directory 返回的结果
        """
        print("\n" + "="*60)
        print("🔍 重复照片检测结果")
        print("="*60)
        
        stats = results.get('stats', {})
        print(f"📊 扫描图片总数: {stats.get('total_scanned', 0)}")
        print(f"🔄 完全相同组数: {stats.get('exact_duplicate_groups', 0)}")
        print(f"🔗 相似照片组数: {stats.get('similar_photo_groups', 0)}")
        
        # 计算可节省空间
        exact_groups = results.get('exact_duplicates', [])
        savings = self.comparator.calculate_space_savings(exact_groups)
        print(f"💾 预计可节省空间: {self.comparator.format_size(savings)}")
        
        # 显示每组重复照片
        print("\n📋 重复照片详情:")
        
        for i, group in enumerate(exact_groups, 1):
            print(f"\n  组 {i} ({len(group)} 张):")
            for j, path in enumerate(group):
                size = os.path.getsize(path) if os.path.exists(path) else 0
                size_str = self.comparator.format_size(size)
                print(f"    {'✓ 保留' if j == 0 else '✗ 删除'}: {os.path.basename(path)} ({size_str})")
        
        # 显示相似照片
        similar_groups = results.get('similar_photos', [])
        if similar_groups:
            print(f"\n🔗 相似照片 ({len(similar_groups)} 组):")
            for i, group in enumerate(similar_groups, 1):
                print(f"\n  相似组 {i}:")
                for item in group[:3]:  # 只显示前3个
                    sim = item.get('similarity', 0) * 100
                    print(f"    {os.path.basename(item['path'])} - {sim:.1f}% 相似")
    
    def cleanup(self, results: Dict, action: str = "move_to_trash", 
                dry_run: bool = False) -> Dict:
        """
        执行清理操作
        
        Args:
            results: scan_directory 返回的结果
            action: 操作类型 ("move_to_trash", "delete", "move")
            dry_run: 是否只模拟操作（不实际删除）
            
        Returns:
            操作结果
        """
        print(f"\n🧹 开始清理... (模式: {'模拟' if dry_run else '实际'})")
        
        deleted = []
        errors = []
        
        # 处理完全相同的照片
        for group in results.get('exact_duplicates', []):
            # 保留第一个，删除其余的
            for path in group[1:]:
                if dry_run:
                    print(f"[模拟] 将删除: {path}")
                    deleted.append(path)
                else:
                    try:
                        if action == "move_to_trash":
                            send2trash.send2trash(path)
                        elif action == "delete":
                            os.remove(path)
                        elif action == "move":
                            # 移动到 deleted 文件夹
                            dest_dir = os.path.join(os.path.dirname(path), 'deleted')
                            os.makedirs(dest_dir, exist_ok=True)
                            dest = os.path.join(dest_dir, os.path.basename(path))
                            shutil.move(path, dest)
                        
                        print(f"✅ 已处理: {os.path.basename(path)}")
                        deleted.append(path)
                    except Exception as e:
                        print(f"❌ 处理失败 {path}: {e}")
                        errors.append({'path': path, 'error': str(e)})
        
        # 处理相似照片（需要更高阈值，这里只做预览）
        print(f"\n⚠️ 相似照片需要手动确认，暂时跳过")
        
        # 生成报告
        report = {
            'timestamp': datetime.now().isoformat(),
            'action': action,
            'dry_run': dry_run,
            'deleted_count': len(deleted),
            'error_count': len(errors),
            'deleted_files': deleted,
            'errors': errors
        }
        
        # 保存报告
        report_path = 'cleanup_report.json'
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"\n📝 报告已保存到: {report_path}")
        print(f"✅ 清理完成! 处理了 {len(deleted)} 个文件")
        
        return report
    
    def get_quick_stats(self, directory: str) -> Dict:
        """
        快速统计目录中的图片情况
        
        Returns:
            统计信息字典
        """
        if not os.path.isdir(directory):
            return {'error': 'Invalid directory'}
        
        files = [f for f in os.listdir(directory) 
                 if os.path.isfile(os.path.join(directory, f)) 
                 and self.is_image_file(f)]
        
        total_size = sum(
            os.path.getsize(os.path.join(directory, f)) 
            for f in files
        )
        
        return {
            'total_files': len(files),
            'total_size': self.comparator.format_size(total_size),
            'extensions': list(self.SUPPORTED_EXTENSIONS)
        }
