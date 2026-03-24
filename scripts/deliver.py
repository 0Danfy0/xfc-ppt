#!/usr/bin/env python3
"""
deliver.py - 文件交付模块
将生成的 PPT 复制到指定位置或上传到云存储
"""

import sys
import os
import shutil
import json

def copy_to_desktop(file_path, new_name=None):
    """
    复制文件到桌面
    
    Args:
        file_path: 原文件路径
        new_name: 新文件名（可选）
    
    Returns:
        新文件路径
    """
    desktop = os.path.expanduser("~/Desktop")
    
    if new_name is None:
        new_name = os.path.basename(file_path)
    
    dest_path = os.path.join(desktop, new_name)
    
    try:
        shutil.copy2(file_path, dest_path)
        print(f"文件已复制到桌面: {dest_path}")
        return dest_path
    except Exception as e:
        print(f"复制失败: {e}")
        return None

def copy_to_output(file_path, output_dir=None):
    """
    复制文件到 output 目录
    
    Args:
        file_path: 原文件路径
        output_dir: 输出目录（可选，默认 xfc-ppt/output）
    
    Returns:
        新文件路径
    """
    if output_dir is None:
        # 获取 xfc-ppt 目录
        script_dir = os.path.dirname(os.path.abspath(__file__))
        output_dir = os.path.join(os.path.dirname(script_dir), "output")
    
    os.makedirs(output_dir, exist_ok=True)
    
    new_name = os.path.basename(file_path)
    dest_path = os.path.join(output_dir, new_name)
    
    try:
        shutil.copy2(file_path, dest_path)
        print(f"文件已保存: {dest_path}")
        return dest_path
    except Exception as e:
        print(f"复制失败: {e}")
        return None

def get_file_info(file_path):
    """
    获取文件信息
    """
    if not os.path.exists(file_path):
        return None
    
    stat = os.stat(file_path)
    
    return {
        "name": os.path.basename(file_path),
        "path": os.path.abspath(file_path),
        "size": stat.st_size,
        "size_mb": round(stat.st_size / (1024 * 1024), 2),
        "modified": stat.st_mtime
    }

def main():
    if len(sys.argv) < 2:
        print("用法:")
        print("  python deliver.py copy-desktop <文件路径> [新文件名]")
        print("  python deliver.py copy-output <文件路径>")
        print("  python deliver.py info <文件路径>")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "copy-desktop" and len(sys.argv) >= 3:
        file_path = sys.argv[2]
        new_name = sys.argv[3] if len(sys.argv) >= 4 else None
        result = copy_to_desktop(file_path, new_name)
        if result:
            print(json.dumps(get_file_info(result), ensure_ascii=False, indent=2))
    
    elif command == "copy-output" and len(sys.argv) >= 3:
        file_path = sys.argv[2]
        result = copy_to_output(file_path)
        if result:
            print(json.dumps(get_file_info(result), ensure_ascii=False, indent=2))
    
    elif command == "info" and len(sys.argv) >= 3:
        file_path = sys.argv[2]
        info = get_file_info(file_path)
        if info:
            print(json.dumps(info, ensure_ascii=False, indent=2))
        else:
            print("文件不存在")
            sys.exit(1)
    
    else:
        print("参数错误")
        sys.exit(1)

if __name__ == "__main__":
    main()
