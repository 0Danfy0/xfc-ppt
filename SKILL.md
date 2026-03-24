# xfc-ppt - AI 智能 PPT 生成技能

## 元数据

| 字段 | 值 |
|------|-----|
| **名称** | xfc-ppt |
| **版本** | 1.0.0 |
| **作者** | QClaw |
| **描述** | 基于 AI 智能生成专业 PPT，支持 SmartArt、图标、思维导图、大模型配图等多种专业布局 |
| **主题** | Vibe PPT - 企业级蓝色商务风格 |
| **依赖** | Node.js 18+, pptxgenjs, react-icons, sharp |
| **输入格式** | .docx, .doc, .txt, Markdown, 纯文本描述 |
| **输出格式** | .pptx |

---

## 主题配色（Vibe PPT）

```
主色（Primary）:   #005293  深蓝 - 企业权威
次色（Secondary）: #0078D4  中蓝 - 科技感
强调（Accent）:    #4472C4  亮蓝 - 视觉焦点
深色背景（Dark）:  #1E3A5F  藏蓝 - 封面/章节页
正文（Text）:      #2C3E50  深灰 - 正文文字
白色（White）:     #FFFFFF  纯白 - 对比色
浅色背景（BG）:    #F5F8FC  极浅蓝 - 内容页背景
灰色（Gray）:      #7F8C8D  中灰 - 辅助文字
```

---

## 调度规则

### 核心流程

```
用户请求 → 意图识别 → 调度决策 → 内容生成 → 排版设计 → 输出交付
```

### 调度策略

| 场景 | 优先级 | 模型选择 | 生图策略 |
|------|--------|----------|----------|
| 文档转PPT | P1 | qwen-max（内容理解强） | 按章节生成装饰图 |
| PPT翻新 | P1 | qwen-max | 复用原图 + 补充生图 |
| 主题生成 | P2 | qwen-max | 全程AI生图 |
| 紧急生成 | P0 | qwen-max | 跳过生图，先出文字版 |

---

## 触发条件

### 触发条件 1：文档转 PPT
**触发词**：
- "总结成 PPT"
- "生成培训PPT"
- "做成幻灯片"
- "转成演示文稿"
- "帮我做个 PPT"

**前置动作**：
1. 读取文档内容（.docx / .doc / .txt）
2. 提取关键章节和要点
3. 调用 LLM 生成 PPT 大纲

### 触发条件 2：PPT 翻新
**触发词**：
- "翻新这个 PPT"
- "重新设计"
- "换风格"
- "升级这个幻灯片"

**前置动作**：
1. 读取原 PPT 内容结构
2. 分析布局和配色
3. 生成新的设计版本

### 触发条件 3：主题生成 PPT
**触发词**：
- "帮我做一份关于 XX 的 PPT"
- "生成一个 XX 主题的演示"
- "做个 XX 培训课件"

**前置动作**：
1. 理解主题和目标受众
2. 调用 LLM 生成完整大纲
3. 按大纲生成内容

---

## 流程与代码调用

### 流程 1：文档转 PPT（完整链路）

```
step 1: 文档读取
  └─ 代码: scripts/read_doc.py
     └─ 依赖: docx2txt, python-docx, LibreOffice
     └─ 输入: ~/Desktop/中建六局...方案.doc
     └─ 输出: 纯文本内容

step 2: 内容分析与大纲生成
  └─ 代码: scripts/llm_client.py → call_llm()
     └─ API: 阿里云百炼 qwen-max
     └─ Prompt: "你是一个PPT大纲生成专家..."
     └─ 输出: JSON大纲 {
       "title": "...",
       "sections": [
         {"num": "01", "title": "...", "content": ["...", "..."]}
       ]
     }

step 3: 装饰图片生成（可选）
  └─ 代码: scripts/generate_images.py
     └─ API: SiliconFlow Kwai-Kolors
     └─ 生成: 封面图、章节分隔图
     └─ 输出: /tmp/ppt_images/cover.png

step 4: PPT 排版生成
  └─ 代码: banana-slides-main/src/core/banana-slides.js
     └─ 调用: BananaSlides 类
        - addCoverSlide()      封面
        - addTocSlide()         目录
        - addSectionSlide()     章节分隔
        - addIconCardsSlide()   图标卡片
        - addTwoColumnSlide()   双栏布局
        - addOrgChartSlide()    组织架构图
        - addListDetailSlide()  列表详情
        - addEndSlide()         结束页
     └─ 输出: Presentation.pptx

step 5: 输出交付
  └─ 代码: scripts/deliver.py
     └─ 复制到: ~/Desktop/ 或 xfc-ppt/output/
     └─ 可选: 上传到云存储生成下载链接
```

### 流程 2：PPT 翻新

```
step 1: 读取原 PPT
  └─ 代码: scripts/read_ppt.py
     └─ 依赖: python-pptx
     └─ 输入: 原PPT.pptx
     └─ 输出: 内容结构和布局信息

step 2: 分析与重新设计
  └─ 代码: banana-slides-main/src/core/banana-slides.js
     └─ 读取原布局
     └─ 应用新配色（新主题）
     └─ 增强视觉效果（添加图标、装饰）

step 3: 重新生成
  └─ 同流程1 step 3-5
```

### 流程 3：主题生成 PPT

```
step 1: 主题理解
  └─ 代码: scripts/llm_client.py → call_llm()
     └─ 输入: 用户描述的主题
     └─ 输出: 完整的PPT大纲和内容

step 2: 内容生成
  └─ 代码: scripts/generate_content.py
     └─ LLM生成每个章节的详细内容
     └─ 输出: 结构化内容JSON

step 3: 排版与生图
  └─ 代码: banana-slides-main/src/core/banana-slides.js
     └─ 按大纲生成每一页

step 4: 输出交付
  └─ 同流程1 step 5
```

---

## 代码调用映射

| 功能 | 调用路径 | 核心方法 |
|------|----------|----------|
| 读取Word文档 | `scripts/read_doc.py` | `read_docx()`, `read_doc()` |
| 读取PPT | `scripts/read_ppt.py` | `read_pptx()` |
| 调用LLM生成大纲 | `scripts/llm_client.py` | `call_llm(prompt)` |
| 生成AI图片 | `scripts/generate_images.py` | `generate_image(prompt, path)` |
| 生成PPT | `banana-slides-main/src/core/banana-slides.js` | `BananaSlides` 类 |
| 渲染图标 | `banana-slides-main/src/utils/icons.js` | `iconToBase64Png()` |
| 交付文件 | `scripts/deliver.py` | `copy_to_desktop()`, `upload_to_cloud()` |

---

## 文件结构

```
xfc-ppt/
├── SKILL.md                          # 本文件（技能说明）
├── config.json                       # 配置文件（API Key、主题配置）
├── scripts/                          # 可执行脚本
│   ├── read_doc.py                   # 文档读取
│   ├── read_ppt.py                   # PPT读取
│   ├── llm_client.py                 # LLM调用（阿里云百炼）
│   ├── generate_images.py            # AI生图（硅基流动）
│   ├── generate_content.py           # 内容生成
│   ├── deliver.py                    # 文件交付
│   └── generate.js                   # 主生成脚本
├── banana-slides-main/               # 核心库（已发布到GitHub）
│   ├── src/
│   │   ├── core/
│   │   │   └── banana-slides.js     # PPT生成主类
│   │   └── utils/
│   │       └── icons.js              # 图标渲染
│   ├── templates/                    # 模板（待扩展）
│   └── index.js                      # 入口
└── output/                           # 输出目录
```

---

## 使用示例

### 示例 1：文档转 PPT

```
用户: "帮我把这个文档做成培训PPT"
     ↓
AI:   "好的，我来帮你生成PPT。首先读取文档内容..."
     ↓
     [执行流程1]
     ↓
AI:   "PPT已生成，共20页，保存在桌面：法人管项目方案_培训版.pptx"
```

### 示例 2：主题生成

```
用户: "做个关于'团队协作'的PPT"
     ↓
AI:   "好的，我来为你创建一个专业的团队协作主题PPT。"
     ↓
     [执行流程3]
     ↓
AI:   "PPT已生成，保存在：团队协作_演示版.pptx"
```

---

## 注意事项

1. **API Key 安全**：config.json 中的 Key 不要提交到 Git
2. **生图限流**：硅基流动 API 有频率限制，每次调用间隔 ≥1秒
3. **文档兼容**：.doc 格式需要 LibreOffice 转换为 .docx
4. **路径处理**：避免中文路径，使用 /tmp 中转

---

## 更新日志

- v1.0.0 (2026-03-24)：初始版本，定义完整技能架构
