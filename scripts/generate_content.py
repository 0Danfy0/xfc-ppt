#!/usr/bin/env python3
"""
generate_content.py - 内容生成模块
调用 LLM 为每个章节生成详细内容
"""

import sys
import json
from llm_client import call_llm

def generate_section_content(section_title, section_points):
    """
    为单个章节生成详细内容
    
    Args:
        section_title: 章节标题
        section_points: 要点列表
    
    Returns:
        详细内容列表
    """
    points_text = "\n".join([f"- {p}" for p in section_points])
    
    prompt = f"""请为以下 PPT 章节生成详细内容。

## 章节标题
{section_title}

## 原有要点
{points_text}

## 要求
1. 每个要点展开为 2-3 句话的详细说明
2. 语言专业、简洁、易懂
3. 适合企业培训/汇报场景
4. 保持逻辑清晰

## 输出格式（JSON）
{{
    "title": "章节标题",
    "content": [
        {{
            "point": "要点1",
            "detail": "详细说明内容..."
        }},
        {{
            "point": "要点2",
            "detail": "详细说明内容..."
        }}
    ]
}}

请直接输出 JSON："""
    
    result = call_llm(prompt, temperature=0.8)
    
    if result:
        try:
            result = result.strip()
            if "```json" in result:
                result = result.split("```json")[1].split("```")[0]
            elif "```" in result:
                result = result.split("```")[1].split("```")[0]
            return json.loads(result.strip())
        except json.JSONDecodeError:
            return {
                "title": section_title,
                "content": [{"point": p, "detail": p} for p in section_points],
                "raw": result
            }
    
    return None

def generate_full_content(outline):
    """
    根据大纲生成完整内容
    
    Args:
        outline: JSON 大纲
    
    Returns:
        完整内容
    """
    full_content = {
        "title": outline.get("title", "PPT标题"),
        "subtitle": outline.get("subtitle", ""),
        "author": outline.get("author", ""),
        "sections": []
    }
    
    for section in outline.get("sections", []):
        section_data = {
            "num": section.get("num", ""),
            "title": section.get("title", ""),
            "eng": section.get("eng", ""),
            "content": []
        }
        
        # 为每个章节生成详细内容
        if "content" in section:
            detailed = generate_section_content(
                section["title"],
                section["content"]
            )
            if detailed:
                section_data["content"] = detailed.get("content", [])
            else:
                section_data["content"] = [
                    {"point": p, "detail": p} 
                    for p in section["content"]
                ]
        
        full_content["sections"].append(section_data)
    
    return full_content

def main():
    if len(sys.argv) < 2:
        print("用法:")
        print("  python generate_content.py <大纲文件.json>")
        sys.exit(1)
    
    outline_file = sys.argv[1]
    
    with open(outline_file, "r", encoding="utf-8") as f:
        outline = json.load(f)
    
    print("正在生成详细内容...")
    full_content = generate_full_content(outline)
    
    # 输出结果
    output_file = outline_file.replace(".json", "_full.json")
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(full_content, f, ensure_ascii=False, indent=2)
    
    print(f"内容已生成: {output_file}")
    print(json.dumps(full_content, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
