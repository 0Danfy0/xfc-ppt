#!/usr/bin/env python3
"""
generate_images.py - AI 生图模块
调用 SiliconFlow Kwai-Kolors 生成 PPT 配图
"""

import sys
import os
import json
import urllib.request
import urllib.error
import time
import random
import string

# API 配置
API_KEY = "sk-ebbchbfhwzbyybtajbwktwpgvbclsmmoviqmbypszeiouqze"
API_URL = "https://api.siliconflow.cn/v1/images/generations"
MODEL = "Kwai-Kolors/Kolors"
IMAGE_SIZE = "1024x1024"
OUTPUT_DIR = "/tmp/ppt_images"

def generate_random_name(length=8):
    """生成随机文件名"""
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

def generate_image(prompt, output_path=None, retry=3):
    """
    生成单张图片
    
    Args:
        prompt: 图片描述
        output_path: 保存路径（可选）
        retry: 重试次数
    
    Returns:
        图片路径或 None
    """
    if not output_path:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        filename = f"img_{generate_random_name()}.png"
        output_path = os.path.join(OUTPUT_DIR, filename)
    
    # 确保目录存在
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    data = {
        "model": MODEL,
        "prompt": prompt,
        "image_size": IMAGE_SIZE,
        "batch_size": 1,
        "num_inference_steps": 20,
        "guidance_scale": 7.5
    }
    
    for attempt in range(retry):
        try:
            req = urllib.request.Request(
                API_URL,
                data=json.dumps(data).encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {API_KEY}",
                    "Content-Type": "application/json"
                },
                method="POST"
            )
            
            with urllib.request.urlopen(req, timeout=120) as response:
                result = json.loads(response.read().decode("utf-8"))
                
                if "error" in result:
                    raise Exception(result["error"].get("message", "Unknown error"))
                
                image_url = result["data"][0]["url"]
                
                # 下载图片
                img_req = urllib.request.Request(image_url)
                with urllib.request.urlopen(img_req, timeout=60) as img_response:
                    with open(output_path, "wb") as f:
                        f.write(img_response.read())
                
                print(f"图片已保存: {output_path}")
                return output_path
                
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait_time = (attempt + 1) * 2
                print(f"触发限流，等待 {wait_time} 秒后重试...")
                time.sleep(wait_time)
            else:
                print(f"HTTP 错误: {e.code}")
                if attempt == retry - 1:
                    return None
        except Exception as e:
            print(f"生成失败: {e}")
            if attempt == retry - 1:
                return None
    
    return None

def generate_cover_image(title, theme="企业培训"):
    """生成封面图"""
    prompt = f"""现代商务风格封面背景图，蓝白渐变，几何图形装饰，
高端企业培训主题，{theme}场景，专业PPT封面背景，
无文字，纯装饰性背景图，高清4K"""
    
    return generate_image(prompt)

def generate_section_image(section_title):
    """生成章节分隔页图"""
    prompt = f"""现代简约章节分隔页背景图，蓝色调，几何线条装饰，
适合PPT章节过渡页，无文字，纯装饰性背景，
科技商务风格，高端设计"""
    
    return generate_image(prompt)

def generate_decorative_image(keyword):
    """生成装饰性图片"""
    prompts = {
        "建筑": "现代建筑工地场景，中国建筑风格，施工安全，专业形象",
        "团队": "商务团队协作场景，办公室环境，专业友好",
        "管理": "企业管理体系，流程图装饰，专业商务",
        "发展": "企业发展战略，蓝图概念，专业进取",
        "创新": "科技创新场景，数字化转型，未来感",
    }
    
    keyword_prompt = prompts.get(keyword, f"{keyword}商务场景")
    
    prompt = f"""现代商务风格装饰图，{keyword_prompt}，
适合PPT配图，高端专业，无文字，高清4K"""
    
    return generate_image(prompt)

def batch_generate(images_config, delay=1.5):
    """
    批量生成图片
    
    Args:
        images_config: 配置列表 [{"prompt": "...", "path": "..."}, ...]
        delay: 每次生成间隔（秒）
    
    Returns:
        成功生成的图片路径列表
    """
    results = []
    
    for i, config in enumerate(images_config):
        print(f"\n[{i+1}/{len(images_config)}] 生成中...")
        
        result = generate_image(
            prompt=config["prompt"],
            output_path=config.get("path")
        )
        
        if result:
            results.append(result)
        else:
            print(f"生成失败: {config['prompt'][:50]}...")
        
        # 避免限流
        if i < len(images_config) - 1:
            time.sleep(delay)
    
    return results

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法:")
        print("  python generate_images.py single <prompt>")
        print("  python generate_images.py cover <标题>")
        print("  python generate_images.py section <章节标题>")
        print("  python generate_images.py batch <配置文件.json>")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "single" and len(sys.argv) >= 3:
        prompt = sys.argv[2]
        result = generate_image(prompt)
        if result:
            print(result)
    
    elif command == "cover" and len(sys.argv) >= 3:
        title = sys.argv[2]
        result = generate_cover_image(title)
        if result:
            print(result)
    
    elif command == "section" and len(sys.argv) >= 3:
        section = sys.argv[2]
        result = generate_section_image(section)
        if result:
            print(result)
    
    elif command == "batch" and len(sys.argv) >= 3:
        config_file = sys.argv[2]
        with open(config_file, "r", encoding="utf-8") as f:
            config = json.load(f)
        results = batch_generate(config)
        print(f"\n成功生成 {len(results)} 张图片")
        for r in results:
            print(r)
    
    else:
        print("参数错误")
        sys.exit(1)
