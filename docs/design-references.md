# 实验室网站设计参考

## 当前页面采用的参考

新版使用北京大学西门的真实照片作为首图。桌面与手机主导航均提供首页、论文、成员、新闻、相册、加入我们六项。首页每个研究方向都有可分享的页内地址。[访客首页](http://127.0.0.1:8096/) · [视网膜编解码](http://127.0.0.1:8096/#area-retinal-encoding)

| 页面 | 参考与采用方式 |
| --- | --- |
| 校园首图 | 沿用清华 NLP 首页的校名、实验室名称、一句研究主旨与校园图组合。本站使用北大西门匾额和彩绘檐梁，标题和主旨为可选取的中英文文字。照片下可查摄影者和许可证。[清华 NLP 首页](https://nlp.csai.tsinghua.edu.cn/) |
| 首页栏目 | 采用 Deng Lab 的代表成果、新闻、相册、资助与合作机构和加入我们顺序。本站先用配图和短文说明各研究方向，再在“代表成果”展示精选论文及原文入口。旧站研究解读在成果区下方可展开。[Deng Lab 首页](https://sjtu-deng-lab.github.io/) |
| 研究表达 | LIKE 按主题介绍实验室，杨耀东主页把具体科研问题与已开展的工作放在一起，HMI 从方向导向项目，FVL 将方向说明与研究配图并置。本站把这几种做法用于视网膜编解码、脉冲网络学习、神经形态视觉三个方向。WISA、H-MT 和 SNNTracker 等具体工作集中在下方的“代表成果”展示。[LIKE Lab](https://likelabpku.github.io/zh/index.html) · [杨耀东](https://yangyaodong.com/) · [HMI Lab](https://pkuhmi.com/) · [复旦 FVL](https://fvl.fudan.edu.cn/) |
| 论文 | 年份筛选下直接显示论文。左栏图可放大，右栏包含会刊和已确认的报告或奖项标记、题名、署名与资源。项目网站、Hugging Face 等资源各有图标；报告和奖项同时用文字、符号与颜色区分。访客可先搜作者或题名，再按年份、会刊或主题缩小范围。[Deng Lab](https://sjtu-deng-lab.github.io/publications/) · [浙大 REAL](https://zjureal.com/zh/publications.html) · [北大 CoRe](https://pku.ai/publications/) · [复旦 FVL](https://fvl.fudan.edu.cn/en/publications.html) |
| 成员与新闻 | 成员姓名在浅色页面用黑色。姓名下方仿照 CoRe，只写简短的机构与职务、培养阶段或校友去向。邮箱、Google Scholar、GitHub、个人主页按已有公开资料配置对应图标，完整经历在个人档案阅读。新闻页沿用清华 NLP 的日期分隔线、左图右文和全文入口。[CoRe 成员](https://pku.ai/people/) · [实验室旧站成员](https://brain-inspired-lab.github.io/team/) · [清华 NLP 新闻](https://nlp.csai.tsinghua.edu.cn/news) |
| 相册与加入 | 相册依 Deng Lab 辨明照片的对象或活动，并单列可追溯到数据集的研究录像。加入总页沿用 FVL 的三类身份入口。访客选定博士、博士后或暑期科研后，在独立指南阅读材料、常见问题和申请渠道。[Deng Lab 相册](https://sjtu-deng-lab.github.io/gallery/) · [FVL 加入页](https://fvl.fudan.edu.cn/en/joinus.html) |
| 全站页脚 | 沿用 MIT CSAIL 的四栏组织。左栏分三行列出北京大学、人工智能研究院和简写地址。简写地址和第二栏的联系入口都通往联系页，可在那里查看完整地址、地图和来访照片。第二栏另列研究解读和数据集，后两栏分别展示研究院标识和公开渠道图标。顶部分隔线沿用当前主题的导航强调色，研究院标识使用红色原图，深色模式加白底。[MIT CSAIL 成员页](https://www.csail.mit.edu/people) |

### 首图研究主旨

校园首图只用一句主旨「理解生物视觉，启发机器智能」概括实验室的研究对象与目标。具体方法和任务放在下方的研究方向与代表成果中。视网膜论文分析神经元对自然影片的放电反应；网络学习论文研究如何在较少时间步内完成推理。相机论文分别展示了图像重建与直接从脉冲流跟踪运动目标的方法。[视网膜编码](https://yuzhaofei.github.io/papers/21-Patterns-Unraveling%20neural%20coding%20of%20dynamic%20natural%20visual%20scenes%20via%20convolutional%20recurrent%20neural%20networks.pdf) · [低延迟脉冲网络](https://proceedings.mlr.press/v267/hao25c.html) · [USP-Gaussian](https://openaccess.thecvf.com/content/CVPR2025/html/Chen_USP-Gaussian_Unifying_Spike-based_Image_Reconstruction_Pose_Correction_and_Gaussian_Splatting_CVPR_2025_paper.html) · [SNNTracker](https://doi.org/10.1109/TPAMI.2025.3610696)

### 首页配色

首页各栏目之间用留白分隔。新闻列表内，相邻两条新闻之间使用细线。

浅色首页使用纯白底 `#FFFFFF`。栏目标题、论文和新闻题名用近黑 `#191B22`，摘要、日期和会刊名用灰色。论文资源、次要入口和页脚链接默认使用中性色。阅读层次参考[北大 LIKE Lab 中文首页](https://likelabpku.github.io/zh/index.html)。

主导航默认使用深灰，当前栏目用实验室界面红 `#B32630` 并显示选中标记。鼠标悬停或用键盘聚焦链接时以红色提示。“查看申请指南”等主要行动使用红底白字。北大校徽使用标识管理办公室的标准红色原图，校方手册所列的北大红网页色为 `#94070A`。[北京大学视觉形象识别系统 · 标准色](https://vim.pku.edu.cn/docs/20240527144814943256.pdf#page=4)

桌面（1440 × 900）和手机（390 × 844）实测：在中英文首页及论文页，普通导航均为深灰 `#595C62`，当前栏目、悬停和键盘焦点均为界面红。手机菜单可展开和收起。

### 当前标识 · NAI 游鱼与飞鸟

一只飞鸟构成徽记的上弧，一条游鱼构成下弧。鸟喙向右，鱼头朝左上；翼尖和叉尾之间留有开口。中央的脑回与芯片共用一条边，外围两种动物的单色剪影围出空间。主色沿用深绛 `#762433`。NAI 在右，下方保留单行全称 **Nature and Artificial Intelligence**。[标准组合](../public/brand/nai/fish-flight/logo.svg) · [完整标识预览](../design/nai/fish-flight/preview.png) · [独立圆徽](../public/brand/nai/fish-flight/emblem.svg)

这次分别参考了动物剪影、学术圆章和科研图形与简称组合的处理方式。构图从上一版脑芯圆徽出发，经 ImageGen 探索鱼身与鸟翼的动作，再以贝塞尔曲线重绘。鱼、鸟、脑芯和字标在 SVG 中均可单独选取。[DeepSeek](https://www.deepseek.com/) · [北京大学视觉识别](https://vim.pku.edu.cn/) · [Berkeley AI Research](https://bair.berkeley.edu/)

中英文网站页头采用上排的徽记与 NAI，浅色主题为深绛色，深色主题反白。常规徽记在 48 像素下能读出鸟喙与鱼尾；32 像素下先读到两道环形剪影。浏览器标签页使用小尺寸圆徽。[桌面应用预览](../design/nai/fish-flight/homepage.png) · [手机应用预览](../design/nai/fish-flight/homepage-mobile.png) · [透明 PNG](../public/brand/nai/fish-flight/logo.png) · [反白 SVG](../public/brand/nai/fish-flight/reverse.svg) · [完整素材包](../design/nai/fish-flight/NAI-fish-flight.zip)

本机验收覆盖 1280 × 800 桌面和 390 × 844 手机。中英文各自切换深浅主题，八种组合均可从成员页点击标识回到同语言首页，手机菜单可展开、收起。提交前运行的 95 项回归测试通过，191 个旧站素材文件校验通过。

<details>
<summary>ImageGen 半圆弧轮廓的精修提示词</summary>

Refine this fish, flying bird, brain-and-chip emblem into a very spare, prestigious design-school identity. Preserve ALL four subjects, original one-color wine ink, and overall circular idea. Strong redesign of peripheral shapes: make the fish and swallow inhabit the top and bottom halves of ONE circular annulus, like a nearly closed broken ring. From a distance the animal silhouettes should trace a strikingly round medallion, and only up close reveal a swallow in flight above and a slender curved fish below. The upper and lower arcs each span close to 180 degrees. Align the paired ends at left and right, with two generous deliberate breaks. Bend the upper bird's long, swept wing and trailing tail into the upper semicircular arc; keep its SMALL projecting beak, a crisp negative wedge beneath the wing and a fine fork at the tail clearly visible. Show it in silhouette with strong points. On the lower arc, articulate a slim tapered river fish in motion, with a strong little fork cut into its tail and a single narrow gill cut. No smiling expression, eye can be a tiny slit, avoid a large round eye, puffed body and separate floating fins. The fish MUST follow the lower half-circle instead of lying straight. Left/right organic asymmetry with the fluid touch of Chinese carved seals; two confident flowing cuts, no ornamental brush textures. Inside this annulus, ENLARGE the combined brain+chip symbol by about 20%; simplify it to two distinctive rounded folds on the left and one clean square processor with a center and 4 to 6 short pins on the right. Cut any dangling stray wire, no secondary round border. Optimize for reading as a small monochrome stamp and favicon. Even white breathing room. Visual character: clever, fluid, intriguing, academic, original. Use ONLY pure flat oxblood #762433 on pristine white. Square composition with margin. No lettering, no wordmark, no text, no mockups or diagram labels. No yin-yang, no whale, no national crest, no bird standing on fish. One stunning unified vector-like emblem, fully on frame.

</details>

### 归档标识 · NAI 脑与芯片圆徽

这版借鉴委托方提供的 BAIR 参考图的排列方式。左侧圆徽由两个半圆组成，左半用有分支的曲线画脑沟，右半用方形内核、封装和管脚画芯片。中线衔接两种线形。右侧的 NAI 用原创紧排粗体，下方单行全称 **Nature and Artificial Intelligence** 与整组标识左右对齐。全称使用 Noto Sans SC 拉丁字形转曲。全组单色深绛 `#762433`，深色底可反白。[标准组合 SVG](../public/brand/nai/brain-chip/logo.svg) · [透明 PNG](../public/brand/nai/brain-chip/logo.png) · [独立圆徽](../public/brand/nai/brain-chip/emblem.svg) · [反白版](../public/brand/nai/brain-chip/reverse.svg)

报告与海报可使用包含全称的标准组合。网站页头高度有限，应用预览使用上排的圆徽和 NAI；独立头像可使用方画布中的圆徽。[完整标识](../design/nai/brain-chip/preview.png) · [页头用紧凑版 SVG](../public/brand/nai/brain-chip/compact.svg) · [中文桌面预览](../design/nai/brain-chip/homepage.png) · [英文手机预览](../design/nai/brain-chip/homepage-mobile.png) · [完整素材包](../design/nai/brain-chip/NAI-logo-kit.zip)

<details>
<summary>ImageGen 构图探索提示词</summary>

Redesign the NAI laboratory identity in reference 1 into an original bold research-group logo. Retain exactly the name 'NAI' and 'Nature and Artificial Intelligence', and the deep wine-red ink (#762433). Reference 2 (BAIR) is only a compositional cue: a compact research illustration at left, forceful acronym at right, smaller full name underneath spanning them both. Do not reproduce the bear, the BAIR letters, or any part of an existing institution logo. New emblem: a simple, beautifully drawn CIRCULAR medallion split vertically exactly in half. The left semicircle represents one cerebral hemisphere seen from above: a softly lobed outer contour suggesting a hemisphere and three to four confident organic gyri and sulci with clear branching, no doodle maze. In the RIGHT semicircle draw a clearly recognizable squared processor package, central die and three sets of chunky stubby pins, with a few right-angle tracks following the perimeter. Fit all of this inside an overall circle. Two brain grooves turn into straight orthogonal traces crossing the central axis, visibly linking the halves. Use a strong consistent weight, rounded joins in the neural half and square terminals in the electronic half, generous openings between strokes. Make it balanced, recognizable and carefully edited like a small scientific printmaker's insignia. To the RIGHT, custom exceptionally bold condensed uppercase sans serif 'NAI', aligned optically to the emblem center, about 85 percent of its height. On ONE continuous baseline below the ENTIRE symbol/acronym row, the exact title-case words 'Nature and Artificial Intelligence', left/right ends optically aligned to the upper block. Visually legible lower line, well-spaced sans type. Output a single finished lockup centered on clean pure white, 2D solid dark burgundy, wide enough for the whole line. No tagline, no issue numbers, no mockup, no grids or labels, no gradient/glow, no extra colors, no 3D or photorealism. Large and carefully kerned type and a bespoke elegant subtly imperfect biological silhouette against precise chip geometry, clear at a glance.

矢量稿重新绘制了脑沟、芯片走线及 NAI 字形，并统一了线宽、字距和下排全称的宽度。

</details>

### 校园与人物素材来源

- 北京大学西门首图由 Bcnof 摄于 2009 年，按 CC BY-SA 3.0 许可使用。本地版本缩放并转为 WebP，提供 1600 和 700 像素两个宽度。图旁保留署名、原图及许可链接。[原图和作者](https://commons.wikimedia.org/wiki/File:PekingUniversityGate.JPG) · [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)
- 成员缺少头像或加载失败时显示北大标识管理办公室提供的标准红色圆形校徽，原文件随站点存放。[北京大学标识管理办公室下载专区](https://vim.pku.edu.cn/xzzq/)
- 黄铁军专访所配图片取自实验室原有人员档案。动态详情图注注明为档案照。相册中的团队照和来访照分别沿用站点设置中的活动说明和地点名称。[黄铁军资料照](https://brain-inspired-lab.github.io/images/team/tiejun-huang.png) · [实验室历史媒体说明](legacy-media.md)

## 历史参考 · 车辆重建录像首屏

以下记录对应此前的录像首屏和群青配色，记录当时的样式、选图与内容取舍。当前页面的结构以本页上半部分为准。[早期同行评分](lab-homepage-benchmark.md) · [录像首屏逐轮评审](editorial-review.md)

### 录像首屏的画面与阅读节奏

| 参考 | 看哪一处 | 本站的取舍 |
| --- | --- | --- |
| MIT CSAIL | 建筑全景占据桌面首屏的大部分空间。研究主题落在场景上，访客可以直接打开对应的研究报道。[首页](https://www.csail.mit.edu/) | 用一段真实观测介绍神经形态视觉。访客先看重建画面，点播放可观察车辆驶过，也可展开三个时刻的画面逐帧比较。 |
| Berkeley BAIR | 首屏的校园影像很宽，标题和说明在各自的底色上清晰可读。往下滚动，人物与研究图文有疏有密，手机上也有明确的先后顺序。[首页](https://bair.berkeley.edu/) | 首段以研究简介和车辆重建画面介绍工作对象。接下来按作品选择 WISA、H-MT 或 SNNTracker，查看其研究方向和贡献。WISA 有实验对照图，H-MT 和 SNNTracker 用短文交代贡献。 |

首页录像取自 recVidarReal2019 的重建演示。固定脉冲相机记录一辆车以约 100 公里/小时驶过。“查看采样帧”可展开动画的第 34、67、134 帧。SNNTracker 在另一项工作中研究如何从脉冲流跟踪多个目标。WISA 使用视网膜神经元的放电重建视频，成果图比较论文表 1 中的两种解码条件。器件外观可在研究方向栏目查看。[汽车演示原图](https://brain-inspired-lab.github.io/images/dataset_image/car-100kmh.gif) · [原始数据与使用条件](https://www.pkuml.org/resources/pku-spike-high-speed.html) · [SNNTracker 摘要](https://pubmed.ncbi.nlm.nih.gov/40956689/) · [WISA 原论文第 5 页](https://eprints.whiterose.ac.uk/id/eprint/229505/1/1-s2.0-S0893608025007439-main.pdf#page=5)

### 当时的配色与识别

实测参考网页的样式，CSAIL 使用黑色 `#000000` 和深灰 `#222222`，BAIR 使用深蓝 `#002676` 和浅灰 `#F3F3F3`。北大 HMI 的强调色为酒红 `#8F1D2B`，清华 NLP 使用紫色 `#7C3AED`。[CSAIL](https://www.csail.mit.edu/) · [BAIR](https://bair.berkeley.edu/) · [北大 HMI](https://pkuhmi.com/) · [清华 NLP](https://nlp.csai.tsinghua.edu.cn/)

本站采用群青 `#273EA5`、近黑 `#191B22`、白色和中性灰。桌面首页左侧展示车辆重建录像，右侧介绍研究。手机先显示研究简介，再显示录像。浅色主题用白底、近黑标题与群青色链接。页首标志的圆心和分段弧线呼应实验室的视觉研究。WISA 结果图用不同点形区分两种解码条件，读者在灰度画面中也能对照数值。

### 当时的栏目衔接

| 参考 | 访客可以怎样走 | 对本站的意义 |
| --- | --- | --- |
| 清华 NLP | 首页的 MiniCPM-V 项目通往代码库和相应的招募条目，成员名录按身份分组，可查单位与研究兴趣。[首页](https://nlp.csai.tsinghua.edu.cn/) · [成员名录](https://nlp.csai.tsinghua.edu.cn/staff) | 本站成员目录可按身份跳读。读者能在负责人条目找到研究方向与公开联系方式，也能从方向页的论文署名进入成员档案。 |
| 北大 CoRe | 从 Analogy 主题能连续读到不同年份的同题论文，再按单篇记录进入作者、代码、数据或补充材料。[首页](https://pku.ai/) · [Analogy 主题页](https://pku.ai/tag/analogy/) | 首页为每个方向选一篇起点。方向详情承接其余相关论文，题名、署名和资源来自同一篇论文记录。 |
| 上海交大 APEX | 研究项目和数据集各有目录，访客可从导航直接寻找要使用的材料。[首页](https://apex.sjtu.edu.cn/) · [项目目录](https://apex.sjtu.edu.cn/projects) | 看到实验样例后，读者可在“研究数据”找到对应项目记录，也可进入完整数据集目录。 |
| 北大 HMI | 首页将研究与申请分别设为入口。申请页在邮箱附近列出简历、研究兴趣、项目链接及与课题组的契合点。[首页](https://pkuhmi.com/) · [申请页](https://pkuhmi.com/join-us) | 研究简介末尾链接成果，主导航和团队栏目通往申请指南。具体材料、收件人和渠道由实验室在申请页维护。 |

### 当时的内页参考

| 参考范围 | 值得沿用的编辑方法 |
| --- | --- |
| 武汉大学 GPCV · 申请 | 研究生申请说明把邮箱、简历与成绩单放在一起，博士后另列程序。本站按申请对象组织，由操作员维护各自需要的材料。[课题组首页](https://gpcv.whu.edu.cn/index.html) · [加入页](https://gpcv.whu.edu.cn/contact.html) |
| 北大 LIKE · 研究方向 | 中文首页三个方向各有“了解相关研究”入口。用本站的方向字段关联论文，可以让读者看完方向说明，继续浏览同一主题的工作。[中文首页](https://likelabpku.github.io/zh/index.html) |
| 浙大 REAL · 项目资源 | HuggingGPT 条目提供论文、代码与演示，其他项目按实际材料给链接。本站论文和数据集也只展示该条目实际公开的资源。[中文首页](https://zjureal.com/zh/index.html) · [项目页](https://zjureal.com/zh/projects.html) |
| 交大 DENG · 团队照片与论文短文 | 会议桌旁的合影写明地点与年份，LatentUM 用一句话写清图文交错推理这一贡献。本站将活动名称与日期写进团队照片自己的图注，并为代表作各写一句可核查的贡献。[首页](https://sjtu-deng-lab.github.io/) |
| 杨耀东 · 个人档案 | 个人介绍附近提供 Google Scholar、DBLP 和联系方式。本站成员页也把已公开的学术主页、联系渠道和论文入口放在姓名附近。[个人主页](https://yangyaodong.com/) |
| 复旦 FVL · 仅论文页 | 按年份浏览题名、原序作者和会刊，读者无需逐篇打开。本站论文库以这些信息作为列表的阅读顺序，并保留主题与关键词组合查找。[论文页](https://fvl.fudan.edu.cn/publications.html) |

### 当时的复核任务

打开桌面和手机首页，请一位初访者说出图里的对象，从感兴趣的方向选一篇论文，并指出它解决了什么问题。想查证实验的访客应能从图走到原论文，想复用数据的访客应能找到发布方和使用条件。申请者则应能从首页找到适用于自己的指南。后台更换首图、结果图和首页数据集的步骤见[操作手册](operations.md)。
