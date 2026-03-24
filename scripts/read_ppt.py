#!/usr/bin/env python3
"""
read_ppt.py - PPT 读取模块
读取 PPT 内容结构和布局信息
"""

import sys
import os
import json
import shutil
import tempfile

def read_pptx(file_path):
    """
    读取 PPT 文件，提取内容和结构
    """
    # 复制到 /tmp 避免中文路径问题
    temp_dir = tempfile.mkdtemp()
    temp_path = os.path.join(temp_dir, os.path.basename(file_path))
    shutil.copy(file_path, temp_path)
    
    try:
        from pptx import Presentation
        from pptx.util import Inches, Pt
        
        prs = Presentation(temp_path)
        
        result = {
            "slide_count": len(prs.slides),
            "slides": []
        }
        
        for i, slide in enumerate(prs.slides):
            slide_data = {
                "index": i + 1,
                "shapes": [],
                "texts": []
            }
            
            for shape in slide.shapes:
                shape_info = {
                    "type": str(type(shape).__name__),
                    "left": shape.left,
                    "top": shape.top,
                    "width": shape.width,
                    "height": shape.height
                }
                
                # 提取文本
                if hasattr(shape, "text") and shape.text.strip():
                    text = shape.text.strip()
                    slide_data["texts"].append(text)
                    shape_info["text"] = text[:200]  # 限制长度
                
                # 形状类型
                if hasattr(shape, "shape_type"):
                    shape_info["shape_type"] = shape.shape_type
                
                slide_data["shapes"].append(shape_info)
            
            result["slides"].append(slide_data)
        
        return result
        
    except ImportError:
        print("错误：需要安装 python-pptx 模块")
        print("运行: pip install python-pptx")
        return None
    except Exception as e:
        print(f"读取 PPT 失败: {e}")
        return None
    finally:
        # 清理临时文件
        shutil.rmtree(temp_dir, ignore_errors=True)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python read_ppt.py <PPT文件路径>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    result = read_pptx(file_path)
    
    if result:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        sys.exit(1)
