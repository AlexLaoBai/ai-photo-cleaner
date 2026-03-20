#!/usr/bin/env python3
"""
AI Photo Cleaner - 命令行入口
使用 AI 技术自动识别和清理重复照片
"""

import click
import os
from pathlib import Path
from photo_cleaner import PhotoCleaner


@click.group()
def cli():
    """AI Photo Cleaner - 智能清理重复照片"""
    pass


@cli.command()
@click.option('--path', '-p', required=True, help='要扫描的目录路径')
@click.option('--recursive/--no-recursive', default=True, help='是否递归扫描子目录')
@click.option('--threshold', '-t', default=0.85, help='相似度阈值 (0-1)')
def scan(path, recursive, threshold):
    """扫描目录中的重复照片"""
    if not os.path.isdir(path):
        click.echo(f"❌ 错误: 目录不存在: {path}")
        return
    
    cleaner = PhotoCleaner({
        'detection': {'threshold': threshold}
    })
    
    results = cleaner.scan_directory(path, recursive=recursive)
    cleaner.preview_duplicates(results)


@cli.command()
@click.option('--path', '-p', required=True, help='要扫描的目录路径')
@click.option('--action', '-a', 
              type=click.Choice(['move_to_trash', 'delete', 'move']), 
              default='move_to_trash',
              help='清理操作类型')
@click.option('--dry-run', is_flag=True, help='模拟运行，不实际删除')
@click.option('--threshold', '-t', default=0.85, help='相似度阈值')
def clean(path, action, dry_run, threshold):
    """扫描并清理重复照片"""
    if not os.path.isdir(path):
        click.echo(f"❌ 错误: 目录不存在: {path}")
        return
    
    cleaner = PhotoCleaner({
        'detection': {'threshold': threshold}
    })
    
    # 扫描
    results = cleaner.scan_directory(path)
    
    # 预览
    cleaner.preview_duplicates(results)
    
    # 确认
    if not dry_run:
        if not click.confirm('\n是否继续执行清理?'):
            click.echo("❌ 已取消")
            return
    
    # 清理
    report = cleaner.cleanup(results, action=action, dry_run=dry_run)
    
    click.echo(f"\n✅ 清理完成!")


@cli.command()
@click.option('--path', '-p', required=True, help='要统计的目录路径')
def stats(path):
    """快速统计目录中的图片情况"""
    if not os.path.isdir(path):
        click.echo(f"❌ 错误: 目录不存在: {path}")
        return
    
    cleaner = PhotoCleaner()
    info = cleaner.get_quick_stats(path)
    
    click.echo(f"\n📊 图片统计 - {path}")
    click.echo(f"  总图片数: {info['total_files']}")
    click.echo(f"  总大小: {info['total_size']}")


@cli.command()
def version():
    """显示版本信息"""
    from photo_cleaner import __version__
    click.echo(f"AI Photo Cleaner v{__version__}")


if __name__ == '__main__':
    cli()
