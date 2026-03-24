#!/usr/bin/env node
/**
 * generate.js - PPT 生成主脚本
 * 
 * 用法:
 *   node generate.js --doc 文档.docx --output output.pptx
 *   node generate.js --topic "团队协作培训" --output output.pptx
 *   node generate.js --refresh 原PPT.pptx --output new.pptx
 */

const BananaSlides = require("../banana-slides-main/src/core/banana-slides");
const fs = require("fs");
const path = require("path");
const { spawn } = require("child_process");
const https = require("https");

// ============ 配置 ============
const CONFIG = {
  siliconflow: {
    apiKey: "sk-ebbchbfhwzbyybtajbwktwpgvbclsmmoviqmbypszeiouqze",
    model: "Kwai-Kolors/Kolors",
    endpoint: "https://api.siliconflow.cn/v1/images/generations",
  },
  alibailian: {
    apiKey: "sk-355a9ca5e8674a9a8783921ef85dc643",
    model: "qwen-max",
    endpoint: "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
  }
};

// ============ 工具函数 ============

function parseArgs() {
  const args = process.argv.slice(2);
  const config = {
    output: "./output/presentation.pptx",
    mode: "doc" // doc | topic | refresh
  };
  
  for (let i = 0; i < args.length; i++) {
    if (args[i] === "--doc" && args[i + 1]) {
      config.mode = "doc";
      config.input = args[++i];
    } else if (args[i] === "--topic" && args[i + 1]) {
      config.mode = "topic";
      config.topic = args[++i];
    } else if (args[i] === "--refresh" && args[i + 1]) {
      config.mode = "refresh";
      config.input = args[++i];
    } else if (args[i] === "--output" && args[i + 1]) {
      config.output = args[++i];
    }
  }
  
  return config;
}

function execPython(script, args = []) {
  return new Promise((resolve, reject) => {
    const py = spawn("python3", [script, ...args]);
    let result = "";
    py.stdout.on("data", d => (result += d));
    py.on("close", code => code === 0 ? resolve(result) : reject(new Error(`Python exited with ${code}`)));
    py.on("error", reject);
  });
}

function callLLM(prompt) {
  return new Promise((resolve, reject) => {
    const data = JSON.stringify({
      model: CONFIG.alibailian.model,
      messages: [{ role: "user", content: prompt }],
      max_tokens: 2000,
      temperature: 0.8
    });

    const req = https.request(
      {
        hostname: "dashscope.aliyuncs.com",
        path: "/compatible-mode/v1/chat/completions",
        method: "POST",
        headers: {
          Authorization: `Bearer ${CONFIG.alibailian.apiKey}`,
          "Content-Type": "application/json",
        },
      },
      res => {
        let body = "";
        res.on("data", c => (body += c));
        res.on("end", () => {
          try {
            const result = JSON.parse(body);
            resolve(result.choices[0].message.content);
          } catch (e) { reject(e); }
        });
      }
    );
    req.on("error", reject);
    req.write(data);
    req.end();
  });
}

function generateImage(prompt, outputPath) {
  return new Promise((resolve, reject) => {
    const data = JSON.stringify({
      model: CONFIG.siliconflow.model,
      prompt,
      image_size: "1024x1024",
      batch_size: 1,
      num_inference_steps: 20,
      guidance_scale: 7.5,
    });

    const req = https.request(
      {
        hostname: "api.siliconflow.cn",
        path: "/v1/images/generations",
        method: "POST",
        headers: {
          Authorization: `Bearer ${CONFIG.siliconflow.apiKey}`,
          "Content-Type": "application/json",
        },
      },
      res => {
        let body = "";
        res.on("data", c => (body += c));
        res.on("end", async () => {
          try {
            const result = JSON.parse(body);
            const imageUrl = result.data[0].url;
            
            // 下载图片
            const file = fs.createWriteStream(outputPath);
            https.get(imageUrl, r => r.pipe(file)).on("finish", () => resolve(outputPath));
          } catch (e) { reject(e); }
        });
      }
    );
    req.on("error", reject);
    req.write(data);
    req.end();
  });
}

async function generateOutlineByDoc(content) {
  console.log("📝 调用 LLM 生成 PPT 大纲...");
  
  const prompt = `你是一个专业的 PPT 设计师。请根据以下文档内容，生成一个结构清晰的 PPT 大纲。

要求：
1. 大纲包含 5-8 个主要章节
2. 每个章节有标题、英文副标题、3-5 个要点
3. 适合企业培训/汇报场景
4. 使用蓝色商务风格

文档内容：
${content.slice(0, 8000)}

请直接输出 JSON 格式：
{
  "title": "PPT标题",
  "subtitle": "副标题",
  "author": "演讲者",
  "sections": [
    {
      "num": "01",
      "title": "章节标题",
      "eng": "ENGLISH TITLE",
      "content": ["要点1", "要点2", "要点3"]
    }
  ]
}`;

  const result = await callLLM(prompt);
  
  try {
    let jsonStr = result.trim();
    if (jsonStr.includes("```json")) {
      jsonStr = jsonStr.split("```json")[1].split("```")[0];
    } else if (jsonStr.includes("```")) {
      jsonStr = jsonStr.split("```")[1].split("```")[0];
    }
    return JSON.parse(jsonStr);
  } catch (e) {
    console.error("大纲 JSON 解析失败，使用默认大纲");
    return getDefaultOutline();
  }
}

async function generateOutlineByTopic(topic) {
  console.log("📝 调用 LLM 根据主题生成 PPT 大纲...");
  
  const prompt = `请为以下主题生成一份完整专业的 PPT 大纲。

主题：${topic}
目标受众：企业员工
要求：
1. 生成 5-8 个主要章节
2. 每个章节有标题、英文副标题、3-5 个要点
3. 适合正式培训/汇报场景
4. 内容专业、有深度

请直接输出 JSON 格式：
{
  "title": "PPT标题",
  "subtitle": "副标题",
  "author": "演讲者",
  "sections": [
    {
      "num": "01",
      "title": "章节标题",
      "eng": "ENGLISH TITLE",
      "content": ["要点1", "要点2", "要点3"]
    }
  ]
}`;

  const result = await callLLM(prompt);
  
  try {
    let jsonStr = result.trim();
    if (jsonStr.includes("```json")) {
      jsonStr = jsonStr.split("```json")[1].split("```")[0];
    } else if (jsonStr.includes("```")) {
      jsonStr = jsonStr.split("```")[1].split("```")[0];
    }
    return JSON.parse(jsonStr);
  } catch (e) {
    console.error("大纲 JSON 解析失败，使用默认大纲");
    return getDefaultOutline();
  }
}

function getDefaultOutline() {
  return {
    title: "法人管项目体制建设实施方案",
    subtitle: "中建六局",
    author: "项目管理部",
    sections: [
      { num: "01", title: "指导思想与适用范围", eng: "GUIDING PRINCIPLES", content: ["核心理念", "指导原则", "适用范围"] },
      { num: "02", title: "实施原则与工作目标", eng: "IMPLEMENTATION PRINCIPLES", content: ["11233管理理念", "实施原则", "工作目标"] },
      { num: "03", title: "管理体系：四大支撑中心", eng: "MANAGEMENT SYSTEM", content: ["管委会", "支撑中心", "组织架构"] },
      { num: "04", title: "管理要求与保障措施", eng: "MANAGEMENT REQUIREMENTS", content: ["核心要求", "保障措施", "时间节点"] },
      { num: "05", title: "监督考核与附则说明", eng: "SUPERVISION", content: ["监督方式", "考核措施", "责任追究"] },
    ]
  };
}

// ============ PPT 生成 ============

async function buildPPT(outline, outputPath) {
  console.log("🎨 开始生成 PPT...");
  
  const banana = new BananaSlides({
    title: outline.title,
    author: outline.author
  });

  // 初始化图标
  await banana.initIcons();

  // 生成装饰图片
  const imgDir = path.dirname(outputPath);
  if (!fs.existsSync(imgDir)) fs.mkdirSync(imgDir, { recursive: true });
  
  let coverBg = null;
  try {
    console.log("生成封面背景图...");
    coverBg = await generateImage(
      "现代企业管理蓝色科技风格几何图形蓝白渐变背景高端商务感PPT封面背景",
      path.join(imgDir, "cover_bg.png")
    );
    await new Promise(r => setTimeout(r, 2000)); // 避免限流
  } catch (e) {
    console.log("封面图生成失败，继续...");
  }

  // 1. 封面
  banana.addCoverSlide(outline.title, outline.subtitle, outline.author, coverBg);

  // 2. 目录
  const tocItems = outline.sections.map(s => ({
    num: s.num,
    title: s.title,
    desc: s.eng
  }));
  banana.addTocSlide(tocItems);

  // 3. 各章节
  for (const section of outline.sections) {
    const sectionBg = section.num === "01" ? banana.colors.PRIMARY :
                      section.num === "02" ? banana.colors.SECONDARY :
                      section.num === "03" ? banana.colors.ACCENT :
                      section.num === "04" ? banana.colors.PRIMARY :
                      banana.colors.SECONDARY;
    
    // 章节分隔页
    banana.addSectionSlide(section.num, section.title, section.eng, sectionBg);
    
    // 内容页（图标卡片）
    const cards = section.content.slice(0, 4).map((c, i) => {
      const icons = ["FaBullseye", "FaBuilding", "FaShieldAlt", "MdTrendingUp"];
      return {
        icon: icons[i % icons.length],
        title: c.slice(0, 10),
        desc: c,
        height: 2.5
      };
    });
    
    banana.addIconCardsSlide(`${section.num}  ${section.title}`, cards);
    
    // 列表详情页
    const items = section.content.map(c => ({
      title: c,
      desc: `关于「${c}」的详细说明和具体要求...`,
      titleSize: 14,
      descSize: 11
    }));
    banana.addListDetailSlide(`${section.num}  详细内容`, items.slice(0, 3));
  }

  // 4. 结束页
  banana.addEndSlide("感谢聆听", "Q&A / 交流互动");

  // 保存
  await banana.save(outputPath);
  return banana.slideCount;
}

// ============ 主流程 ============

async function main() {
  console.log("🚀 xfc-ppt PPT 生成器\n");
  
  const config = parseArgs();
  
  let outline;
  let content = "";

  // 读取文档或主题
  if (config.mode === "doc") {
    console.log(`📄 读取文档: ${config.input}`);
    try {
      content = await execPython(
        path.join(__dirname, "read_doc.py"),
        [config.input]
      );
      console.log(`文档长度: ${content.length} 字符`);
    } catch (e) {
      console.log("文档读取失败，使用默认内容");
      content = "法人管项目体制建设实施方案...";
    }
    outline = await generateOutlineByDoc(content);
  } else if (config.mode === "topic") {
    outline = await generateOutlineByTopic(config.topic);
  } else {
    console.log("未知模式");
    process.exit(1);
  }

  console.log("\n📋 PPT 大纲:");
  console.log(`标题: ${outline.title}`);
  console.log(`章节数: ${outline.sections.length}`);
  outline.sections.forEach(s => {
    console.log(`  ${s.num}. ${s.title}`);
  });

  // 生成 PPT
  const slideCount = await buildPPT(outline, config.output);

  console.log("\n" + "=".repeat(50));
  console.log(`✅ PPT 生成完成！`);
  console.log(`文件: ${config.output}`);
  console.log(`页数: ${slideCount} 页`);
  console.log("=".repeat(50));
}

// 入口
main().catch(err => {
  console.error("生成失败:", err);
  process.exit(1);
});
