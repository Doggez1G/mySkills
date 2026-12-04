---
name: ppt-master-huawei
description: AI驱动的SVG内容生成系统。可将输入内容转换为高质量的SVG页面并导出为PPTX格式。当用户提出“创建PPT”、“制作演示文稿”、“生成PPT”、“制作PPT”、“创建幻灯片”等或提及“ppt-master-huawei”时，使用当前skill。
version: 0.0.4
metadata:
  author: h30043639
  category: tool
---

# PPT Master Huawei Skill

> AI驱动的SVG内容生成系统。可将输入内容转换为高质量的SVG页面并导出为PPTX格式。 

## 标准工作流 (Standard Workflow)

**工作流**: `创建工作区 → 输入源标准化 → 智能切片与内容提炼 → SVG生成与质检闭环 → PPTX合成交付`

### 步骤 1：初始化动态工作区
* **动作:** 创建一个新的唯一的运行时工作区：`${WORKSPACE_DIR} = <当前项目根目录>/UUID/`
* **初始化目录结构:**
```text
${WORKSPACE_DIR}/
├── input/      # 存放标准化后的输入源文件
├── content/    # 存放直接由材料提炼、切片后的单页标准文案 (.md)
└── svg/        # 存放通过质检的纯净 SVG 矢量文件
```

---

### 步骤 2：输入源标准化 (Input Normalization)

* **目标:** 统一不同格式的输入，确保进入下游的数据均为标准 Markdown。
* **执行逻辑:**
* **场景 A (纯文本/直接输入):** 若用户直接提供文本，将其序列化写入 `${WORKSPACE_DIR}/input/xx.md`。
* **场景 B (外部文件依赖):** 若用户提供了文件附件或路径（如 `.pdf`, `.docx`），调用转换脚本：
```bash
python3 ${SKILL_DIR}/scripts/file_conversion_cli.py --input_path <用户文件路径> --output_path ${WORKSPACE_DIR}/input/filename.md
```

---

### 步骤 3：智能切片与内容提炼 (Direct Content Slicing)
🚧 **GATE**：前2步已完成；源内容已准备就绪（Markdown文件、用户提供的文本或对话中描述的需求均有效）。

* **核心逻辑:** AI 深度解析文本，根据信息总量与内在逻辑，将其切分为 $N$ 页高度饱满、结构独立的 PPT 单页文案。
* **生成标准:** 阅读 `references/content_spec.md`。必须直接提炼出各页的主标题、副标题、二级模块、前置加粗列表或 Markdown 表格。
* **篇幅控制:** 若用户未指定页数，整体页数降至最低，单页正文字数严格控制在 **500 - 1000 字**，确保 16:9 版面饱满。
* **输出:** 按页码顺序命名并保存为标准内容块：`${WORKSPACE_DIR}/content/content1.md`, `content2.md`, ..., `contentN.md`。**（注意：此时不包含封面和目录文案，仅为核心内容页）**。

---

### 💡 步骤 4：视觉主题定义与 SVG 智能生成质检 (重构重点)

🚧 **GATE**：步骤 3 已完成，已确定核心内容页总数 $N$。
#### 4.1 视觉主题
确保**全套 PPT 视觉风格高度统一**
阅读 `references/svg_spec.md` 严格遵从svg_spec.md里描述的主题风格，字体，模版等。

#### 4.2 封面页生成 (`page1.svg`)
* **死板替换:** 提取 `source.md` 中的核心标题，读取 `references/cover_template.svg`将{title}直接死板替换。其余不能改变。

#### 4.3 动态目录页生成 (`page2.svg`)
* **联动切片结果:** AI 读取 `content/` 目录下实际生成的 $N$ 个文件，提取每个 `content[X].md` 的**主标题**。

#### 4.4 内容页循环生成 (`page3.svg` 到 `pageN+2.svg`)
* 范围界定：针对 `content/` 目录下从 content[1].md开始的所有文件，生成对应的系列 SVG 页面（索引从 page3.svg 开始映射）。
* 沉浸式阅读体验：每一页 SVG 都应视为一个独立的视觉载体。需深度解读 Markdown 内容，遵从 `references/svg_spec.md`规范设计生成svg。
* 满版式设计（Full-bleed Layout）：
拒绝稀疏排版，追求“信息密集型”美学。
内容需充分延展以占满整页画布，确保视觉重心的稳定与信息传达的高效性。
在保证信息密度的同时，严格遵从规范，确保风格统一。

#### 4.5 自愈质检循环 (Quality Gate)
> ⚠️ **强管控:** 无论是封面、目录还是内容页，每一页 SVG 必须通过脚本验证，否则禁止进入下一页，防止错误累积。
1. 生成/修复当前的 `pageXXX.svg`。
2. 触发自动化质量检查（检查元素溢出、未闭合标签、字体缺失等）：
```bash
python3 ${SKILL_DIR}/scripts/svg_quality_check_cli.py --svg_file ${WORKSPACE_DIR}/svg/page[X].svg
```
3. **条件分支评估:**
* **若通过 (Pass):** 继续处理下一页。
* **若失败 (Fail):** 捕获 CLI 输出的错误报告（如：`Text overflow at line 5` 或 `Invalid XML`），将错误反馈注入 AI 上下文，**启动自我修复渲染**，重新生成该页，直至通过（上限 3 次，超时则降级使用安全版式）。

---

### 步骤 5：PPTX 合成与成果交付
* **逻辑:** 将 `${WORKSPACE_DIR}/svg/` 中所有过检的矢量页面打包编排为统一的幻灯片文件。
* **执行命令:**
```bash
python3 ${SKILL_DIR}/scripts/svg_to_pptx_cli.py --svg_dir ${WORKSPACE_DIR}/svg/ --output <用户指定路径或工作区根目录>/presentation.pptx
```
* **完成交付:** 向用户汇报结果，输出一个简报，告诉最终生成的 `.pptx` 绝对路径。