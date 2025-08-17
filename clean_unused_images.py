#!/usr/bin/env python3
"""
清理未使用的图片文件
"""

import os
import re
from pathlib import Path

def main():
    # 已使用的图片列表（从文档中提取）
    used_images = {
        'image_8ef14e53.png',
        'image_152c439e.png', 
        'image_cddfe52e.png',
        'image_ebb7a060.jpg'
    }
    
    # 图片目录
    image_dir = Path('images/130a6135')
    
    if not image_dir.exists():
        print("图片目录不存在")
        return
    
    # 获取所有图片文件
    all_images = set()
    for file in image_dir.iterdir():
        if file.is_file() and file.name.startswith('image_'):
            all_images.add(file.name)
    
    # 找出未使用的图片
    unused_images = all_images - used_images
    
    print(f"总图片数: {len(all_images)}")
    print(f"已使用图片数: {len(used_images)}")
    print(f"未使用图片数: {len(unused_images)}")
    
    if unused_images:
        print("\n🗑️  准备删除以下未使用的图片:")
        for img in sorted(unused_images):
            print(f"  - {img}")
        
        # 删除未使用的图片
        deleted_count = 0
        for img in unused_images:
            img_path = image_dir / img
            try:
                img_path.unlink()
                deleted_count += 1
                print(f"✅ 已删除: {img}")
            except Exception as e:
                print(f"❌ 删除失败 {img}: {e}")
        
        print(f"\n🎉 清理完成！删除了 {deleted_count} 张未使用的图片")
        
        # 显示剩余文件
        remaining_files = list(image_dir.iterdir())
        print(f"📁 剩余图片文件: {len(remaining_files)} 个")
        for file in sorted(remaining_files):
            print(f"  - {file.name}")
    else:
        print("\n✅ 没有发现未使用的图片文件")

if __name__ == "__main__":
    main()
