#!/usr/bin/env python3
"""
llm_client.py - LLM 调用模块
调用阿里云百炼 qwen-max 生成 PPT 大纲和内容
"""

import sys
import json
import urllib.request
import urllib.error

# API 配置
API_KEY = "sk-355a9ca5e8674a9a8783921ef85dc643"
API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
MODEL = "qwen-max"
MAX_TOKENS = 2000

def call_llm(prompt, temperature=0.7):
    """
    调用 LLM 生成内容
    
    Args:
        prompt: 提示词
        temperature: 温度参数（0-1，越高越有创意）
    
    Returns:
        LLM 生成的文本内容
    """
    data = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": MAX_TOKENS,
        "temperature": temperature
    }
    
    req = urllib.request.Request(
        API_URL,
        data=json.dumps(data).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        },
        method="POST"
    )
    
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        print(f"API 错误: {e.code} - {error_body}", file=sys.stderr)
        return None
    except Exception as e:
        print(f"请求失败: {e}", file=sys.stderr)
        return None

def generate_outline(title, content, num_sections=5):
    """
    根据文档内容生成 PPT 大纲
    
    Args:
        title: PPT 标题
        content: 文档内容
        num_sections: 章节数量
    
    Returns:
        JSON 格式的大纲
    """
    prompt = f"""你是一个专业的 PPT 设计师。请根据以下文档内容，生成一个结构清晰的 PPT 大纲。

## 要求
1. 大纲必须包含 {num_sections} 个主要章节
2. 每个章节要有小标题和 3-5 个要点
3. 适合企业培训/汇报场景
4. 使用蓝色商务风格

## 文档内容
{content[:8000]}

## 输出格式（严格遵循 JSON）
{{
    "title": "PPT标题",
    "subtitle": "副标题（可选）",
    "author": "演讲者/部门",
    "sections": [
        {{
            "num": "01",
            "title": "章节标题",
            "eng": "ENGLISH TITLE",
            "content": [
                "要点1",
                "要点2",
                "要点3"
            ]
        }}
    ]
}}

请直接输出 JSON，不要有其他内容："""
    
    result = call_llm(prompt, temperature=0.7)
    
    if result:
        try:
            # 尝试提取 JSON
            result = result.strip()
            if "```json" in result:
                result = result.split("```json")[1].split("```")[0]
            elif "```" in result:
                result = result.split("```")[1].split("```")[0]
            
            return json.loads(result.strip())
        except json.JSONDecodeError:
            print("JSON 解析失败，返回原始内容")
            return {"title": title, "sections": [], "raw": result}
    
    return None

def generate_content_by_section(section_title, section_content):
    """
    为特定章节生成详细内容
    """
    prompt = f"""请为以下 PPT 章节生成详细内容。要求：
1. 每个要点展开 2-3 句话的说明
2. 使用专业但易懂的语言
3. 适合培训/汇报场景

## 章节标题
{section_title}

## 原有要点
{section_content}

请输出详细的内容描述："""
    
    return call_llm(prompt, temperature=0.8)

def generate_theme_ppt(topic, audience="企业员工"):
    """
    根据主题生成完整 PPT 大纲（无需原始文档）
    """
    prompt = f"""请为以下主题生成一份完整专业的 PPT 大纲。

## 主题
{topic}

## 目标受众
{audience}

## 要求
1. 生成 5-8 个主要章节
2. 每个章节有标题、英文副标题、3-5 个要点
3. 适合正式培训/汇报场景
4. 内容专业、有深度

## 输出格式
{{
    "title": "PPT标题",
    "subtitle": "副标题",
    "author": "演讲者",
    "sections": [
        {{
            "num": "01",
            "title": "章节标题",
            "eng": "ENGLISH TITLE",
            "content": ["要点1", "要点2", "要点3"]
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
            return {"title": topic, "sections": [], "raw": result}
    
    return None

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法:")
        print("  python llm_client.py outline <文档内容>")
        print("  python llm_client.py theme <主题>")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "outline" and len(sys.argv) >= 3:
        content = sys.argv[2]
        result = generate_outline("PPT大纲", content)
    elif command == "theme" and len(sys.argv) >= 3:
        topic = sys.argv[2]
        result = generate_theme_ppt(topic)
    else:
        result = None
    
    if result:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        sys.exit(1)
