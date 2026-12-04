# SVG 幻灯片渲染引擎与排版设计规范 (SVG Slide Generation Guide)

本规范定义了如何将文本素材通过纯 SVG 技术，严格依照 16:9 宽屏比例及 PPT 兼容性底层逻辑，转化为可直接用于 PPTX 转换的原生、高品质、可编辑单页幻灯片资产。

## 目标
严格按照【设计规范】与【标准模板】转换成一张“一页纸/单页幻灯片”规格的 SVG 图表。
**核心目标：确保整体视觉的美观、克制与呼吸感，严禁内容超出中央内容画布的物理范围，且严禁组件间发生无谓的重叠。**

## Design Principles (设计规范)

### 1. 尺寸与排版比例
- 固定使用标准 16:9 宽屏比例（`viewBox="0 0 1280 720"`）。
- **内容画布物理边界**：所有生成的图表、文字、流程节点，其坐标范围必须严格限制在 `X: [40, 1240]`，`Y: [90, 650]` 矩形盒子内部。

### 2. 严格调色板与配色原则
为了增强视觉统一性，降低视觉复杂度，必须严格遵守以下**“常规红灰黑、克制使用、严禁滥用”**的配色原则：
- **常规元素**：如非绝对必要，一般线框、线条、装饰图形等元素**必须使用灰色系**配色。
- **文字颜色**：正文与指标文字**必须使用黑色（`accent5`）**，非特殊情况不得使用灰色，以确保清晰度。
- **强调用色**：强调类文字、核心标题、强调类线框或特定架构图中的主要部分，**可酌情使用红色系**。**严禁大面积、大量使用红色**，避免造成页面混乱。
- **高级渐变色使用**：仅允许在部分特定的图形元素绘制或特殊标签中**克制使用渐变色**（需在 `<defs>` 中定义并用 `fill="url(#id)"` 引用），以丰富图形层次，且必须作为形状的主体填充。**严禁滥用渐变色，严禁仅将其作为图层叠加。**

| 变量名 | HEX 值 | 官方描述 | 强制用途规范 |
| :--- | :--- | :--- | :--- |
| `title` | `#C00000` | 华为红 | 仅用于幻灯片主标题、极少数核心强调 |
| `accent1` | `#C7000A` | 深红色 | 酌情用于强调类文字、主要线框、架构图核心部分 |
| `accent2` | `#E9002F` | 亮红色 | 仅用于极少数需要高亮、警示的次要强调状态 |
| `accent3` | `#F4A100` | 琥珀色 | 特殊异色系情况：警告、注意、次要重点标签 |
| `accent4` | `#FFFF00` | 纯黄色 | 特殊异色系情况：高对比度背景标签、特殊高亮 |
| `accent5` | `#232323` | 深黑色 | **全局正文、普通文字、核心指标文字的唯一首选色** |
| `accent6` | `#666666` | 中灰色 | 辅助说明文字、禁用状态文字 |
| `hlink` | `#919191` | 中浅灰色 | **常规线框、普通线条、背景网格、不需强调的图形首选色** |
| `folHlink` | `#C4C4C4` | 浅灰色 | 弱化分隔线、次要装饰线条 |
| `lt` | `#FFFFFF` | 纯白色 | 基础底色 |

❌ **禁止使用黑色背景白色文字的组合配色**

### 3. 字体与文本修饰规范
- 全局使用属性：`font-family="微软雅黑, sans-serif"`。字体大小根据版面和内容关系做调整。
- **文本修饰（`text-decoration`）**：支持使用原生的文本修饰属性，它们将完美映射至 PPT 格式中。
  - `underline`：下划线，用于核心术语、链接或特定强调。示例：`<text text-decoration="underline">核心术语</text>`
  - `line-through`：删除线，用于前后数据对比、已移除项展示。示例：`<tspan text-decoration="line-through" fill="#666666">旧值</tspan>`
  - *注：支持在 `<text>` 内部的 `<tspan>` 上进行局部修饰。*
- **文本粗体**：用于标题等强调性部分。
  - 示例：`<text font-weight="bold">粗体文本</text>`

#### 单一逻辑行与行内文本片段规范（Inline Text Runs）
为了确保生成的 SVG 能够完美转换为本地 PPTX 的原生可编辑单行文本框，必须严格遵守以下行内多样式排版规则：
- **核心原则：一个逻辑行 = 单个 `<text>` 标签**
  同一行内即使有颜色、粗细、字号的变化，**必须**使用单个 `<text>` 元素包裹，并通过行内 `<tspan>` 子元素进行局部样式控制。**绝对禁止使用多个相邻的 `<text>` 元素来拼接成一行**。
- *原因*：转换器会将同一个 `<text>` 下的每个 `<tspan>` 映射为 PPT 文本框内的不同文本片段（Runs）。如果拆成多个 `<text>`，在 PPT 中会生成多个独立的碎片文本框，导致后期极难编辑且容易对齐错位。
✅ **正确做法**（单个 `<text>`，包含两个文本片段，PPT 中为一个整体行）：
```xml
<text x="100" y="200" font-size="24" fill="#232323">
  实现<tspan fill="#C7000A" font-weight="bold">10倍</tspan>效率提升
</text>
```

❌ **错误做法**（拆分为三个并排的 `<text>`，在 PPT 中会碎成三个独立的框）：
```xml
<text x="100" y="200" font-size="24" fill="#232323">实现</text>
<text x="160" y="200" font-size="24" fill="#C7000A" font-weight="bold">10倍</text>
<text x="240" y="200" font-size="24" fill="#232323">效率提升</text>
```

* **⚠️ 行内强调的 `<tspan>` 绝不能携带 `x`/`y`/`dy` 属性**
行内用于局部改变颜色或粗细的 `<tspan>` 绝不能包含 `x`、`y` 或 `dy`！因为这些属性标志着新一行的开始，转换器遇到它们会强制将其切分为独立的 PPT 文本框（`dx` 属性是安全的，可用于微调字距）。只有在**确实需要强制换行**时，才允许在 `<tspan>` 上设置 `x` 或 `dy`。
* **多行 `<text>` 的逐行强调规范**
如果需要在一个文本块内进行多行排版，允许使用外部负责换行的 `<tspan>`（带有 `x` 且配合 `dy` 或 `y`），并在其内部**嵌套**行内 `<tspan>` 来实现局部的颜色或粗细高亮。
✅ **正确做法**（多行文本，且每行都有核心数据高亮）：
```xml
<text x="80" y="190" font-size="18" fill="#232323">
  <tspan x="80" dy="0">完成率<tspan fill="#C7000A" font-weight="bold">98%</tspan>超预期</tspan>
  <tspan x="80" dy="35">成本降低<tspan fill="#E9002F" font-weight="bold">¥120万</tspan></tspan>
</text>
```

❌ **错误做法**（严禁通过 `<tspan x="...">` 在同一行内进行多列跨度跳跃）：
```xml
<text x="100" y="200" font-size="18" fill="#232323">
  <tspan x="100">左列</tspan><tspan x="600" font-weight="bold">右列</tspan>
</text>
```
*注：在 tspan 上使用 `x` 会被视作换行，导致单行被拆分为独立文本框。对于标准的多列布局，请直接编写两个或多个完全独立的 `<text>` 元素。*

* **核心信息高亮提炼原则（Lift Key Information）**
**默认要求**：拒绝大段平铺直叙的“文字墙”。必须使用 `<tspan fill="..." font-weight="bold">` 将句子中的关键洞察和核心数据“提炼”出来，使其具备极强的视觉可读性。
* **必须高亮的内容**：
* 关键数据与结果：百分比（如 `98%`）、倍数（如 `10倍`）、绝对金额/数值（如 `12亿元`）。
* 对比与趋势：涨跌、增减、前/后、目标/实际（如 `同比增长35%`）。
* 核心名词：每句话中 1~2 个真正承载核心业务逻辑的名词或核心术语。
* **严禁高亮的内容**：连词、常见动词、泛指的普通名词、纯修饰性形容词、以及结构性文本（如页脚、坐标轴标签、图例等）。
* **高亮配色**：严格使用调色板中的红色核心强调色（`accent1` 或 `accent2`），严禁滥用。

❌ **错误做法**（无差别的纯色文本，核心洞察被淹没）：
```xml
<text x="80" y="200" font-size="20" fill="#232323">
  2024年公司营收同比增长35%达到12亿元创历史新高
</text>
```

✅ **正确做法**（相同的一行字，通过行内 tspan 将核心数据完美提炼）：
```xml
<text x="80" y="200" font-size="20" fill="#232323">
  2024年公司营收同比<tspan fill="#C7000A" font-weight="bold">增长35%</tspan>达到<tspan fill="#C7000A" font-weight="bold">12亿元</tspan>创历史新高
</text>
```

### 4. 视觉表现与信息重构（针对 {CONTENT} 区域）
禁止使用纯文字列表。必须根据【文本素材】的数据逻辑，转化为以下视觉组件之一或组合：
- **数据展示 (图表)**：包含具体数据或对比时，必须绘制原生 SVG 图表（如柱状图、折线图、环形图或 KPI 数字大卡片），图表须带有点位标签与轴线。
- **流程展示 (流程图)**：涉及步骤或阶段时，用 `<rect>` 表示节点，用 `<path>` 或 `<line>` 绘制连线。禁止使用 marker 属性，箭头一律使用 `<polygon>`（三角形）硬编码绘制。
- **时间线/里程碑 (时间轴)**：涉及时间历程时，绘制水平或垂直轴线，配以圆形节点与清晰的时序文字标注。
- **对比展示 (表格)**：涉及多维度对比时，使用 `<line>` 绘制网格，表头加粗，保持严格的行列对齐。
- **严禁重叠**：计算好图标与图形的大小，不要与文字相重叠。
- **要点增强 (图标占位符)**：在关键结论或标题前，使用以下严格的占位符语法插入图标：
```xml
<use data-icon="chunk-filled/图标名" x="位置" y="位置" width="48" height="48" fill="#HEX颜色"/>
```

*常用图标名参考：`arrow-trend-up`, `arrow-trend-down`, `circle-checkmark`, `triangle-exclamation`, `lightbulb`, `chart-bar`, `target`, `trophy`, `star*`

### 5. 元素语义化分组与动画准备规范（Element Grouping - 强制要求）
为了使生成的幻灯片在导出为 PPTX 格式时能够保留清晰的图层组，并完美支持 PPT 原生的**单元素逐个入场动画**，必须对图形元素进行严格的语义化分组：

* **核心原则**：必须将逻辑上相关的元素，包裹在带有显式 `id` 的 `<g>` 标签中。这会在 PPTX 中生成原生的组合对象，不仅便于后期选择、移动和编辑，还能作为动画的稳定锚点。
* **⚠️ 动画禁用属性**：严禁使用 `<g opacity="...">` 组合透明度（参见第 5 节 F 项）。必须使用纯净的 `<g id="...">` 组合。
* **入场动画额度控制**：在 `{CONTENT}` 区域内部，**必须保证划分出 3~8 个核心内容语义组（`<g id="...">`）**。每个内容组在 PPT 中都将映射为一个独立的动画步长。
* **页面固定组件（页面背景/页眉/页脚等）的自动过滤机制**：
转换器会自动识别并过滤包含特定 Chrome 标识的顶层组，使它们在页面加载时直接显示，不参与入场动画序列。**必须遵守以下命名规范，且严禁剥离其 `<g>` 外壳**：
* *识别标识（不分大小写，用 `-` 或 `_` 分隔）*：`background`, `bg`, `decoration`, `decor`, `header`, `footer`, `chrome`, `watermark`, `pagenumber`, `pagenum`。
* *合规示例*：`<g id="bg-texture">`、`<g id="cover-footer">`、`<g id="page-header">` 等组将保持可编辑性，但会自动跳过动画。

* **高频组件分组对照表**：

| 业务组件单元 | 必须包含在同一个 `<g>` 内的元素 |
| --- | --- |
| **数据卡片 / 面板** | 背景矩形 (`<rect>`) + 图标占位符 + 核心指标数字 + 标题文本 + 辅助描述文本 |
| **流程图步骤节点** | 步骤数字圆圈 / 图标 + 节点主标题 + 步骤详细描述 |
| **列表条目单元** | 项目符号 / 序号图标 + 条目标题 + 描述正文 |
| **图标文字组合** | 图标元素 + 紧邻的标签/数值文本 |
| **页面装饰簇** | 具有相关性的修饰性几何图形（如多重圆环、点阵、修饰线条） |

* **🚫 绝对禁止的分组误区**：
1. 严禁把 `{CONTENT}` 区域内的所有元素粗暴地塞进一个巨大的单一 `<g>` 中，这会导致整个幻灯片只有一步动画。
2. 严禁让大量的原子级元素（如单独的 `<rect>`、`<text>`、`<path>`）零散地裸露在顶层而不建组。
3. 严禁过度碎片化分组（例如为每一个图标、每一行文字单独建组），这会导致 PPT 点击次数过多、体验极差。
4. 严禁使用没有任何语义的匿名组（如 `<g>`），**所有顶层语义组必须带有清晰的 `id` 属性**（如 `id="card-1"`, `id="step-discover"`）。

* **规范代码示例**：
```xml
<g id="card-efficiency-metrics">
  <rect x="60" y="115" width="565" height="260" rx="20" fill="#F5F5F5"/>
  <use data-icon="chunk-filled/arrow-trend-up" x="108" y="163" width="44" height="44" fill="#C7000A"/>
  <text x="105" y="270" font-size="56" font-weight="bold" fill="#C7000A">10倍<tspan font-size="30" fill="#232323"> 效率提升</tspan></text>
  <text x="105" y="320" font-size="18" fill="#666666">成功将业务生产周期从数天级别缩短至数小时。</text>
</g>
```

### 6. 高级高级线条、图形与 PPT 兼容性高级规范

为了确保导出的 SVG 能完美转化为本地 PPTX 原生形状，必须严格遵守以下高级图形属性：

#### A. 虚线与点线边框 (`stroke-dasharray`)

使用标准的预设模式，以确保其能完美转换为 PPTX 的预设线型：

* `4,4`（Dash）：常规虚线、区域分隔线。
* `2,2`（Dot/sysDot）：微弱的点线边框、占位符外框。
* `8,4`（Long dash）：时间轴连接线、流程引导箭头。
* `8,4,2,4`（Long dash-dot）：技术图纸边框、尺寸标注线。

#### B. 拐角连接控制 (`stroke-linejoin`)

控制折线或多边形拐角的相交表现，映射至 PPTX 原生连接类型：

* `round`（圆角连接）：平滑的折线图、有机图形。
* `bevel`（斜角连接）：技术图表、工程逻辑图。
* `miter`（尖角连接，默认）：锐角矩形、标准箭头边缘。

#### C. 元素旋转 (`transform: rotate`)

支持对 `rect`, `circle`, `line`, `path`, `polygon`, `text` 等所有元素进行精准旋转，语法必须为：`transform="rotate(角度)"` 或 `transform="rotate(角度, cx, cy)"`（其中 cx, cy 为旋转中心点，正数为顺时针）。

#### D. 环形图/饼图弧线路径 (`Arc Paths`)

绘制饼图或环形图部门时，**必须使用三角函数精确计算端点坐标，严禁估算**。

* **计算公式**（中心点 `cx, cy`，半径 `r`，角度 `θ`）：
`x = cx + r × cos(θ × π / 180)`
`y = cy + r × sin(θ × π / 180)`
* **核心原则**：
1. 必须从 **-90°**（12点钟方向）开始，依顺时针方向绘制。
2. 每个扇区跨越的角度为 `百分比 × 360°`。
3. 当扇区角度 > 180° 时，大弧标志（`large-arc-flag`）必须设为 `1`，否则为 `0`。
4. 顺时针外弧的 `sweep-direction` 设为 `1`，逆时针返回的内弧设为 `0`。
5. 必须严格验证所有扇区角度总和等于 360°，且最后一个扇区的终点必须与第一个扇区的起点完全重合。

#### E. 斜线/对角线上的多边形箭头

**严禁在倾斜的连接线上直接使用固定的正向三角形作为箭头**（会导致指向错误）。必须根据线条的方向向量计算三角形的三个顶点：

* **计算方法**（已知线段从 `(x1, y1)` 到 `(x2, y2)`）：
1. 方向向量：`dx = x2 - x1`, `dy = y2 - y1`
2. 归一化：`len = √(dx² + dy²)`, `ux = dx / len`, `uy = dy / len`
3. 法向量（垂直方向）：`px = -uy`, `py = ux`
4. 箭头顶点（Tip） = `(x2, y2)`
5. 后翼点 1 = `(x2 - ux × 12 + px × 5, y2 - uy × 12 + py × 5)`
6. 后翼点 2 = `(x2 - ux × 12 - px × 5, y2 - uy × 12 - py × 5)`
使用 `<polygon points="顶点,后翼1,后翼2"/>` 硬编码绘制。

#### F. PPT 核心兼容性替代方案

| 禁止的语法结构 | 正确的替代方案 | 禁用原因 |
| --- | --- | --- |
| `fill="rgba(255,255,255,0.1)"` | `fill="#FFFFFF" fill-opacity="0.1"` | PPT 无法识别 rgba 语法 |
| `<g opacity="0.2">...</g>` | 在每个子元素上单独设置 `fill-opacity` 或 `stroke-opacity` | PPT 无法识别组不透明度 |
| `<image opacity="0.3"/>` | 在图片上方叠加一层 `<rect fill="背景色" opacity="0.7"/>` 遮罩层 | PPT 无法识别图片不透明度 |

**Mnemonic**: PPT does not recognize rgba, group opacity, or image opacity.

## Technical Constraints (技术与代码质量约束)

1. **绝对禁止的元素/属性**：
* 严禁使用 `<style>` 标签、`class` 属性。所有样式必须通过元素的固有属性（如 `fill`, `stroke`, `font-size`, `font-weight`, `text-anchor` 等）进行显式声明。
* 严禁使用 `<mask>`, `<foreignObject>`, `<textPath>`, `@font-face`, `<animate>`, `<script>` 标签。

2. **文本排版与防溢出要求**：
* 同一行内若有颜色、粗细变化，必须在单个 `<text>` 内部使用 `<tspan>` 控制。
* 根据预估字数合理安排文本换行（用多个相对 y 轴偏移的 tspan 或精确计算的 text 换行），并根据容器宽度控制字数，严禁文字因过长而冲出中央画布。

3. **元素组织**：
* 顶层必须使用 `<g id="...">` 进行语义化分组（例如：`#title-group`, `#content-group`, `#footer-group`）。

4. **XML 语法严格约束**：
* 属性值必须使用双引号包裹。
* 严禁在属性值或纯文本内容中直接出现未转义的 `<` 或 `>` 字符。小于号必须转义为 `&lt;`，大于号必须转义为 `&gt;`。
* *正确示例*：`<text fill="#C00000">核心 &lt; 目标</text>`

## Execution Steps

1. **标题解析**：读取【文本素材】的标题，替换模板中的 `{PAGE_TITLE}`，保持其原有的定位与属性不变。
2. **内容评估与优化**：评估【文本素材】的信息量。如果内容过多，必须以专业商业分析师的视角进行合并、精简、提取金句或关键指标，删减低价值修饰词，确保不捏造任何原始文本中不存在的数据，将其浓缩为最适合 16:9 单页传达的架构。
3. **内容可视化建模**：将步骤2处理后的内容，严格依照【设计规范】的组件要求进行视觉化建模，计算好精确的坐标（X在40~1240，Y在90~650之间），生成用于替换 {CONTENT} 的 SVG 代码，确保不捏造任何原始文本中不存在的数据。
4. **页脚保留**：替换PAGE_NUMBER为真实页码，其余部分（包括文本、变量占位符和 `<image>` 标签）进行**原封不动**的复制。保留logo、保留logo。

## Cover Template (封面页模版)

仅将{title}直接死板替换。其余不能改变
```xml
<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="1280" height="720" viewBox="0 0 1280 720"><rect x="0" y="0" width="1279.5" height="720" fill="#FFFFFF"/>
<g id="shape-2" data-name="Image 0">
<image href="background.png" x="0" y="0" width="1280" height="720" preserveAspectRatio="none"/>
</g>
<g id="shape-3" data-name="Text 0">
<rect x="127.95" y="144" width="494.76" height="48" fill="none"/>
<text x="137.55" y="185.07" text-anchor="start" xml:space="preserve" font-family="微软雅黑, sans-serif" font-size="42.67" fill="#1F0203" font-weight="bold"><tspan fill="#1F0203" font-size="42.67" font-weight="bold">{{title}}</tspan></text>
</g>
<g id="shape-4" data-name="Text 1">
<rect x="57.98" y="661" width="94.9" height="21" fill="none"/>
<text x="67.58" y="679.4" text-anchor="start" xml:space="preserve" font-family="微软雅黑, sans-serif" font-size="16" fill="#1F0203"><tspan fill="#1F0203" font-size="16">Security Level:</tspan></text>
</g></svg>
```

## Standard Template (内容页模板)

```xml
<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">
  <rect width="1280" height="720" fill="#FFFFFF"/>
  
  <g id="title-group">
    <text x="30" y="50" text-anchor="start" xml:space="preserve" font-family="微软雅黑, sans-serif" font-size="32" fill="#C00000" font-weight="bold">{PAGE_TITLE}</text>
  </g>
  
  <g id="content-group">
    <rect x="40" y="90" width="1200" height="560" fill="#FFFFFF" fill-opacity="0.5" rx="8"/>
    {CONTENT}
  </g>
  
  <g id="footer-group" font-family="Arial, sans-serif" font-size="13" fill="#1D1D1B">
    <text x="77" y="683" text-anchor="start" xml:space="preserve">{PAGE_NUMBER}</text>
    <text x="125" y="683" text-anchor="start" xml:space="preserve">Huawei Proprietary - Restricted Distribution</text>
    <image href="logo.png" x="1070" y="663" width="133" height="28" preserveAspectRatio="none"/>
  </g>
</svg>
```