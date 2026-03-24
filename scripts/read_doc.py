#!/usr/bin/env python3
"""
read_doc.py - 文档读取模块
支持 .docx, .doc, .txt 格式
"""

import sys
import os
import subprocess
import tempfile

def read_docx(file_path):
    """读取 .docx 文件"""
    try:
        import docx2txt
        text = docx2txt.process(file_path)
        return text
    except ImportError:
        print("错误：需要安装 docx2txt 模块")
        print("运行: pip install docx2txt")
        return None

def read_doc(file_path):
    """读取旧版 .doc 文件（通过 LibreOffice 转换）"""
    try:
        # 复制到临时目录
        temp_dir = tempfile.mkdtemp()
        temp_path = os.path.join(temp_dir, os.path.basename(file_path))
        
        # 复制文件
        import shutil
        shutil.copy(file_path, temp_path)
        
        # 使用 LibreOffice 转换为 docx
        base_name = os.path.splitext(os.path.basename(file_path))[0]
        output_dir = os.path.join(temp_dir, "output")
        os.makedirs(output_dir, exist_ok=True)
        
        result = subprocess.run([
            "/Applications/LibreOffice.app/Contents/MacOS/soffice",
            "--headless",
            "--convert-to", "docx",
            "--outdir", output_dir,
            temp_path
        ], capture_output=True, text=True, timeout=60)
        
        if result.returncode != 0:
            print(f"LibreOffice 转换失败: {result.stderr}")
            return None
        
        # 读取转换后的文件
        converted_path = os.path.join(output_dir, base_name + ".docx")
        if os.path.exists(converted_path):
            return read_docx(converted_path)
        else:
            print(f"转换后的文件不存在: {converted_path}")
            return None
            
    except subprocess.TimeoutExpired:
        print("错误：LibreOffice 转换超时")
        return None
    except Exception as e:
        print(f"读取 .doc 文件失败: {e}")
        return None

def read_txt(file_path):
    """读取纯文本文件"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except UnicodeDecodeError:
        try:
            with open(file_path, 'r', encoding='gbk') as f:
                return f.read()
        except:
            return None

def read_document(file_path):
    """
    主入口：根据文件扩展名自动选择读取方式
    """
    if not os.path.exists(file_path):
        print(f"文件不存在: {file_path}")
        return None
    
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext == '.docx':
        return read_docx(file_path)
    elif ext == '.doc':
        return read_doc(file_path)
    elif ext == '.txt':
        return read_txt(file_path)
    else:
        print(f"不支持的文件格式: {ext}")
        return None

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python read_doc.py <文件路径>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    content = read_document(file_path)
    
    if content:
        print(content)
    else:
        sys.exit(1)
