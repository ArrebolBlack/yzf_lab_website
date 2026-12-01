# 实验室主页与参考栏目导航

2026 年 12 月 1 日复访。下表收录首轮调研中的 **138 个团队、研究机构及历史站点**，按原有 11 组排列。点击团队或机构名称打开首页，点击栏目名称直达论文库、成员页或其他参考入口。

## 复访结果

后续专题另考察了北大 HMI 的首页研究与申请入口、北大 CoRe 的团队活动记录，以及杨耀东个人页的联系方式和学术资料。这三站的详细取舍与国内外匿名对照见[逐轮排除评审](editorial-review.md#逐轮排除与新增站点)。原始样本统计沿用下表口径。

| 入口 | 站内正文可读 | 正文待核 | 相关资料可读 | 访问失败 | 合计 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 首页 | 122 | 12 | 0 | 4 | 138 |
| 参考栏目 | 114 | 9 | 9 | 6 | 138 |

126 条记录在原首页或参考栏目至少一处取得了实质内容。其余 12 条在“值得看什么”栏末附已复访的院校或研究所页面，可继续查找负责人、团队介绍或学术报道。

首页与参考栏目共 276 个入口。相同网址和仅片段标识不同的网址共用一次请求，合计 266 个不同地址，其中 256 个返回 HTTP 200。此外单独复访了上述 12 个佐证地址。按原链接协议发送 GET，请求跟随 HTTP 重定向，HTTPS 保留证书校验，读取页面标题、静态正文、章节标题和锚点。

“正文待核”包括脚本空壳、框架、跳转提示，以及只有栏目标题或控件而缺少条目的页面。“相关资料”标明仓库、内容源、上级机构或负责人资料等实际去向。“值得看什么”沿用前一轮观察。本轮静态访问未操作筛选、表单、下载和移动端界面。

## 静态复访后补读的 12 条记录

下表补充浏览器实际加载或替代入口的结果。上方统计以及下方各校表格记录的是同一批原始网址的静态复访，以便日后用同一口径复查。

| 团队 | 进一步看到什么 | 直达入口 |
| --- | --- | --- |
| 清华 THUNLP | 浏览器加载后可读成员名录，含师资、博士后、学生及往届成员 | [成员](https://nlp.csai.tsinghua.edu.cn/staff/) |
| 清华 IIIS MARS | 论文路由加载出带编号、作者和原文入口的条目 | [论文](https://group.iiis.tsinghua.edu.cn/~marslab/#/publications) |
| 南大 MODELS | 中英页面列教师、博士生、硕士生及校企合作 | [团队](https://cs.nju.edu.cn/zhangtian/) · [英文](https://cs.nju.edu.cn/zhangtian/?lang=en) |
| 北理工 PIE | 首页的三个研究方向分别配有说明，下方有硕博、博士后和实习生招募。论文页本轮浏览器复访仍未加载出正文 | [首页](https://pie-lab.cn/) · [论文](https://pie-lab.cn/publication) |
| 天津大学 ML/DM | 成果列表可按年查看，页面也提供筛选、趋势图和词云。本轮所见更新时间字段为“未知” | [论文库](https://ml-dm-tju.pages.dev/publications) |
| 吉林大学 JLU-ICS | 浏览器加载后可按年份阅读题名、作者和会刊 | [成果](https://jlu-ics.github.io/publications/) |
| 重庆大学艾斌课题组 | 原栏目显示与首页相同的正文。沿首页导航找到现行研究页，列六个方向和各自任务 | [首页](https://ailabcqu.com/) · [现行研究方向](https://ailabcqu.com/research) · [原栏目](https://www.ailabcqu.com/page105) |
| 浙大 IDG | 浏览器加载后可按主题、年份等查论文，部分工作提供系统或演示入口 | [成果](https://zjuidg.org/#publications) |
| 中科院自动化所 3DV | HTTPS 入口握手失败，原域 HTTP 页面可读到团队的招生指南 | [招生指南](http://www.3dv.ac.cn/recruit/) |
| 中科院自动化所脑图谱与类脑智能实验室 | HTTPS 证书校验失败，原域 HTTP 可读学术交流会报道 | [学术交流会](http://brain-ai.ia.ac.cn/tzgg/202602/t20260203_823064.html) |
| 北大 VCL | 本轮主站超时，学院报道可核对所属团队和成果 | [学院报道](https://sai.pku.edu.cn/info/1088/2377.htm) |
| 上海交大 EPIC（张林峰组） | 本轮主站 TLS 握手失败，另可阅读学院教师介绍和团队公开仓库 | [学院介绍](https://sai.sjtu.edu.cn/cn/facultydetails/zzjs/zhanglinfeng) · [团队仓库](https://github.com/SJTU-EPIC-Lab) |

## 院校与地区

- [清华大学（16）](#group-1)
- [北京大学（15）](#group-2)
- [上海交通大学（17）](#group-3)
- [复旦大学与浙江大学（17）](#group-4)
- [中国科学技术大学与南京大学（18）](#group-5)
- [中科院自动化所与计算所（15）](#group-6)
- [其他 985 京津（9）](#group-7)
- [其他 985 东北与山东（8）](#group-8)
- [其他 985 华东与华南（7）](#group-9)
- [其他 985 华中（7）](#group-10)
- [其他 985 西部（9）](#group-11)

<a id="group-1"></a>

### 清华大学

| 团队或机构 | 首页复访 | 参考栏目及复访 | 值得看什么（前一轮） |
| --- | --- | --- | --- |
| [清华大学 · CRAFT Lab 处理器与基础软件实验室](<https://craft.cs.tsinghua.edu.cn/>) | 正文可读 | [论文库](<https://craft.cs.tsinghua.edu.cn/publication/>) · 正文可读 | 首页分列精选成果和最新论文，观察访客如何进入可检索的完整论文库。 |
| [清华大学 · 交互式人工智能课题组（CoAI）](<https://coai.cs.tsinghua.edu.cn/>) | 正文可读 | [发表文章](<https://coai.cs.tsinghua.edu.cn/articles>) · 正文可读 | 先看研究方向图卡，再看文章、工具和招聘入口如何分工。 |
| [清华大学 · 自然语言处理实验室（THUNLP）](<https://nlp.csai.tsinghua.edu.cn/>) | 脚本页，未取得静态正文 | [团队成员](<https://nlp.csai.tsinghua.edu.cn/staff/>) · 脚本页，未取得静态正文 | 成员页记录校友去向，可与独立的入组说明搭配阅读。 另见[清华计算机系 · 刘知远](<https://www.cs.tsinghua.edu.cn/info/1121/7037.htm>)。 |
| [清华大学 · 图形与几何计算组（Graphics & Geometric Computing Group）](<https://cg.cs.tsinghua.edu.cn/>) | 框架首页，仅见兼容提示 | [研究项目](<https://cg.cs.tsinghua.edu.cn/research_main.htm>) · 正文可读 | 研究页按年归档项目，摘要之后给出代码或项目入口。 |
| [清华大学 · 数据库研究组（Database Group）](<https://dbgroup.cs.tsinghua.edu.cn/>) | 正文可读 | [历年论文](<https://dbgroup.cs.tsinghua.edu.cn/publications.htm>) · 正文可读 | 对照课题组的历史论文清单与导师个人站，观察两者如何衔接。 |
| [清华大学 · 统计人工智能与学习组（TSAIL）](<https://ml.cs.tsinghua.edu.cn/>) | 正文可读 | [成员与校友](<https://ml.cs.tsinghua.edu.cn/people.html>) · 正文可读 | 看成员和校友如何分列，以及旧组站怎样把访客引至导师近作。 |
| [清华大学 · 路由技术研究组（Routing Lab）](<https://routing.netlab.tsinghua.edu.cn/tiki-index.php>) | 正文可读 | [研究主题](<https://routing.netlab.tsinghua.edu.cn/tiki-index.php>) · 与首页同址 | 同一页按研究主题列代表论文，也留出成员和申请联系入口。 |
| [清华大学 · 智能技术与系统实验室](<https://ai.cs.tsinghua.edu.cn/>) | 正文可读 | [下属研究组](<https://ai.cs.tsinghua.edu.cn/info/1154/1068.htm>) · 正文可读 | 观察系属实验室怎样汇集多个课题组、师资资料与培养动态。 |
| [清华大学 · 多模态感知与智能机器人 MARS Lab](<https://group.iiis.tsinghua.edu.cn/~marslab/>) | 脚本页，未取得静态正文 | [论文路由](<https://group.iiis.tsinghua.edu.cn/~marslab/#/publications>) · 客户端路由，未取得论文正文 | 比较双语研究简介和按时间排列的论文条目，看会议信息如何标示。 另见[清华交叉信息院 · 赵行](<https://iiis.tsinghua.edu.cn/info/1079/3657.htm>)。 |
| [清华大学 · 智能系统与机器人实验室（ISR Lab）](<https://group.iiis.tsinghua.edu.cn/~isrlab/>) | 正文可读 | [论文库](<https://group.iiis.tsinghua.edu.cn/~isrlab/publication/>) · 正文可读 | 用机器人项目图介绍团队，论文另设搜索与过滤入口。 |
| [清华大学 · ARChip Lab](<https://group.iiis.tsinghua.edu.cn/~maks/>) | 正文可读 | [论文清单](<https://group.iiis.tsinghua.edu.cn/~maks/publications.html>) · 正文可读 | 对照论文的年份、会议信息和独立新闻页，留意栏目更新节奏。 |
| [清华大学 · 决策智能实验室（DI Lab）](<https://people.iiis.tsinghua.edu.cn/~dilab/>) | 正文可读 | [研究亮点](<https://people.iiis.tsinghua.edu.cn/~dilab/research.html>) · 正文可读 | 首页交代研究议题和招生对象，人员和组内活动另有入口。 |
| [清华大学 · 杜韬课题组（Tao Du's Group）](<https://people.iiis.tsinghua.edu.cn/~taodu/>) | 正文可读 | [种子项目](<https://people.iiis.tsinghua.edu.cn/~taodu/seed/index.html>) · 仅见向项目新址跳转的提示 | 看导师与团队共用页面时，如何用项目预览、视频和代码呈现成果。 |
| [清华大学 · AI Theory Group](<https://sites.google.com/view/jingzhao/our-group>) | 正文可读 | [院方课题组介绍](<https://iiis.tsinghua.edu.cn/en/Research/Research_Groups/AI_Theory_Group.htm>) · 院方课题组介绍可读 | 从导师站的团队页转到院方研究介绍，对照两处内容的分工。 |
| [清华大学 · 交互式具身智能课题组（｜E｜ Lab）](<https://maureenzou.github.io/lab.html>) | 研究简介可读，成员与项目列表待加载 | [项目内容源](<https://maureenzou.github.io/content/labworks.md>) · 站内 Markdown 文件，可读项目条目 | 从成员与指导关系进入带演示图或视频的研究项目。 |
| [清华大学 · MEOW Lab（刘淼课题组）](<https://aptx4869lm.github.io/>) | 正文可读 | [论文锚点](<https://aptx4869lm.github.io/#publications>) · 同页正文可读，锚点存在 | 用页内锚点串联成果、成员和申请入口，观察长页的阅读顺序。 |

<a id="group-2"></a>

### 北京大学

| 团队或机构 | 首页复访 | 参考栏目及复访 | 值得看什么（前一轮） |
| --- | --- | --- | --- |
| [北京大学 · LIKE Lab｜语言智能与知识工程实验室](<https://likelabpku.github.io/>) | 正文可读 | [论文库](<https://likelabpku.github.io/publications.html>) · 正文可读 | 论文支持按年份、关键词或发表状态查找，联系页区分申请与合作。 |
| [北京大学 · Camera Intelligence Lab｜相机智能实验室](<https://camera.pku.edu.cn/>) | 正文可读 | [论文列表](<https://camera.pku.edu.cn/publication>) · 正文可读 | 对照带缩略图的论文卡与分人群申请说明，观察资源和材料放在哪里。 |
| [北京大学 · HMI Lab｜人机智能实验室](<https://pkuhmi.com/>) | 正文可读 | [加入我们](<https://pkuhmi.com/join-us>) · 正文可读 | 首页给研究与申请两个入口，加入页再列联系渠道和申请材料。 |
| [北京大学 · OSS Lab｜开源软件数据分析实验室](<https://osslab-pku.org/>) | 正文可读 | [发表论文](<https://osslab-pku.org/publications/>) · 正文可读 | 短段落写清近期研究问题与学生机会，论文清单保留会刊和 DOI。 |
| [北京大学 · Programming Languages Lab｜程序设计语言实验室](<https://pl.cs.pku.edu.cn/en/>) | 正文可读 | [开放岗位](<https://pl.cs.pku.edu.cn/en/Open_Positions.htm>) · 正文可读 | 成员页细分在读、校友和访问者，岗位页将要求、材料与导师放在一起。 |
| [北京大学 · PKU-DAIR｜数据与智能实验室](<https://pkudair.site/>) | 脚本页，未取得静态正文 | [前端项目仓库](<https://github.com/PKU-DAIR/DAIR_Portal_FE#readme>) · GitHub 仓库可读，未核到指定锚点 | 对照团队新旧内容站与公开仓库，观察成员、成果和动态如何维护。 |
| [北京大学 · SOAR Group｜软硬件协同体系结构实验室](<https://soar.group/>) | 正文可读 | [测量数据集](<https://soar.group/projects/hsrnet/dataset.html>) · 正文可读 | 从单项研究的摘要、发表渠道一路找到可检索的数据。 |
| [北京大学 · 高可信软件技术教育部重点实验室](<https://hcst.pku.edu.cn/>) | 正文可读 | [科研项目](<https://hcst.pku.edu.cn/xsyj/xm.htm>) · 正文可读 | 观察多团队平台怎样区分项目、标准、开放课题与年度报告。 |
| [北京大学 · ZERO Lab｜林宙辰课题组](<https://zero-lab-pku.github.io/>) | 正文可读 | [论文库](<https://zero-lab-pku.github.io/publication/>) · 正文可读 | 从可筛选的论文聚合页点进作者资料，观察成员身份如何区分。 |
| [北京大学 · VCL Lab｜可视计算与学习实验室](<https://vcl.pku.edu.cn/>) | 请求超时 | [学术成果](<https://vcl.pku.edu.cn/publication>) · 请求超时 | 留意首页精选成果与分方向团队的入口，可与完整论文页对照。 另见[北大智能学院 · VCL 获奖报道](<https://sai.pku.edu.cn/info/1088/2377.htm>)。 |
| [北京大学 · POSS｜智能车辆与移动机器人实验室](<https://poss.pku.edu.cn/index.html>) | 正文可读 | [论文清单](<https://poss.pku.edu.cn/papers.html>) · 正文可读 | 看传统组站如何分开项目、教学与开放资源，并从录用动态直达论文。 |
| [北京大学 · RAIL｜机器人自主与智能实验室](<https://liuhx111.github.io/lab.html>) | 正文可读 | [负责人主页](<https://liuhx111.github.io/>) · 同域负责人资料可读 | 单页锚点组织方向和成员，联培身份直接标在团队名单中。 |
| [北京大学 · PKU CoRe Lab｜认知推理实验室](<https://pku.ai/>) | 正文可读 | [发表论文](<https://pku.ai/publications/>) · 正文可读 | 按研究标签或作者寻找论文，再从单项条目转到代码、视频和演示。 |
| [北京大学 · 智能计算与感知实验室](<https://ics.pku.edu.cn/index.htm>) | 正文可读 | [研究方向](<https://ics.pku.edu.cn/kxyj/Rserchyjfx/index.htm>) · 正文可读 | 成员按培养阶段与校友分组，教学、招生与合作联系各有入口。 |
| [北京大学 · AIMIA Lab｜陈杰课题组](<https://aimia-pku.github.io/>) | 正文可读 | [研究与成果](<https://aimia-pku.github.io/research/>) · 正文可读 | 观察互动图怎样解释研究方向，以及论文筛选如何沿用方向分类。 |

<a id="group-3"></a>

### 上海交通大学

| 团队或机构 | 首页复访 | 参考栏目及复访 | 值得看什么（前一轮） |
| --- | --- | --- | --- |
| [上海交通大学 · DENG Lab](<https://sjtu-deng-lab.github.io/>) | 正文可读 | [发表论文](<https://sjtu-deng-lab.github.io/publications/>) · 正文可读 | 精选工作用一句话说明贡献，再给论文、代码和延伸阅读入口。 |
| [上海交通大学 · 并行与分布式系统研究所（IPADS）](<https://ipads.sjtu.edu.cn/zh/>) | 正文可读 | [团队成员](<https://ipads.sjtu.edu.cn/zh/members/>) · 正文可读 | 从按角色分组的成员名单进入个人详情，再对照项目与活动栏目。 |
| [上海交通大学 · 软件定义云计算架构实验室（SDIC）](<https://sdic.sjtu.edu.cn/>) | 正文可读 | [研究成果](<https://sdic.sjtu.edu.cn/publication/>) · 正文可读 | 在简洁中文站中查阅分年成果，看作者、会刊、原文如何排列。 |
| [上海交通大学 · 机器智能基础与应用实验室（MIFA Lab）](<https://mifa.sjtu.edu.cn/>) | 正文可读 | [在读成员锚点](<https://mifa.sjtu.edu.cn/#CurrentMembers>) · 同页正文可读，锚点存在 | 把招生说明、在读成员与校友放在同一页，成员名下列研究成果。 |
| [上海交通大学 · 数字媒体与计算机视觉实验室（DMCV）](<https://dmcv.sjtu.edu.cn/>) | 正文可读 | [论文清单](<https://dmcv.sjtu.edu.cn/publication/>) · 正文可读 | 看成果动态如何链接会议原文，招生和课程如何进入主导航。 |
| [上海交通大学 · 安全人工智能与机器人学习实验室（SAIL Lab，顾尚定组）](<https://sail-research-lab.github.io/>) | 正文可读 | [研究与项目](<https://sail-research-lab.github.io/projects.html>) · 正文可读 | 看软件、教程与研究项目怎样分栏，科研动态如何连到论文和报告。 |
| [上海交通大学 · 空间认知与机器人自主智能实验室（ScaleLab）](<https://scalelab-sjtu.github.io/>) | 正文可读 | [加入实验室](<https://scalelab-sjtu.github.io/join.html>) · 正文可读 | 把入门指南、必读论文与招募说明并列，方便潜在成员了解研究。 |
| [上海交通大学 · Real Life & Real Learning Lab（RL² Lab）](<https://gaoyue.sjtu.edu.cn/>) | 正文可读 | [成员名录](<https://gaoyue.sjtu.edu.cn/members.html>) · 正文可读 | 首页按问题介绍代表作，成员页可按姓名、角色或方向查找。 |
| [上海交通大学 · 可持续架构与智能实验室（SAIL，李超组）](<https://www.cs.sjtu.edu.cn/sail/index-cn.html>) | 正文可读 | [团队成员](<https://www.cs.sjtu.edu.cn/sail/people-cn.html>) · 正文可读 | 看双语站怎样分组展示成员、研究项目与带日期的团队动态。 |
| [上海交通大学 · APEX 数据与知识管理实验室](<https://apex.sjtu.edu.cn/>) | 正文可读 | [导师与成员](<https://apex.sjtu.edu.cn/members>) · 正文可读 | 比较首页四类研究方向与成员页上的组长、导师信息如何对应。 |
| [上海交通大学 · SJTU-ReThinkLab（严骏驰组）](<https://thinklab.sjtu.edu.cn/>) | 正文可读 | [项目与资助](<https://thinklab.sjtu.edu.cn/projects-rethinklab-20260823.html>) · 正文可读 | 项目、论文与活动独立成页，成员以首页段落和团队直达入口呈现。 |
| [上海交通大学 · Zheng Lab（郑双佳实验室）](<https://zhenglab.sjtu.edu.cn/>) | 正文可读 | [发表论文](<https://zhenglab.sjtu.edu.cn/index.php?c=category&id=3>) · 正文可读 | 把研究贡献说明与出版条目放在成果页，岗位和研究方法另设栏目。 |
| [上海交通大学 · DeepDelta Lab（崔少波组）](<https://deepdeltalab.github.io/>) | 正文可读 | [招募岗位](<https://deepdeltalab.github.io/vacancies>) · 正文可读 | 对照双语招募页的外链和长期岗位日期，观察细节如何影响可信度。 |
| [上海交通大学 · 高效精确智能计算实验室（EPIC Lab，张林峰组）](<https://zhanglinfeng.tech/>) | TLS 握手失败 | [中文站](<https://www.zhanglinfeng.tech/index_chinese.html>) · TLS 握手失败 | 观察导师和组站共页时，成员、最新动态与年度成果怎样分层。 另见[上交人工智能学院 · 张林峰](<https://sai.sjtu.edu.cn/cn/facultydetails/zzjs/zhanglinfeng>)。 |
| [上海交通大学 · Computing Technology Laboratory（CLab，程远组）](<https://cyuan328.github.io/>) | 正文可读 | [招聘与招生](<https://cyuan328.github.io/position/>) · 正文可读 | 从四项主导航找到岗位联系人，也可从论文条目转至出版方。 |
| [上海交通大学 · 机器视觉与智能组（MVIG，卢策吾组）](<https://www.mvig.org/>) | 正文可读 | [发表论文](<https://www.mvig.org/publications.html>) · 正文可读 | 从视觉项目卡进入项目站，再对照附图、代码和原文的长论文表。 |
| [上海交通大学 · 人工智能教育部重点实验室](<https://ailab-moe.sjtu.edu.cn/>) | 正文可读 | [实验室简介](<https://ailab-moe.sjtu.edu.cn/overview/introduction/>) · 正文可读 | 观察平台型站点如何区分研究专题、机构介绍与合作交流。 |

<a id="group-4"></a>

### 复旦大学与浙江大学

| 团队或机构 | 首页复访 | 参考栏目及复访 | 值得看什么（前一轮） |
| --- | --- | --- | --- |
| [复旦大学 · 视觉与学习实验室（FVL）](<https://fvl.fudan.edu.cn/>) | 正文可读 | [加入我们](<https://fvl.fudan.edu.cn/joinus.html>) · 正文可读 | 加入页区分博士后、研究生和本科生，可直接比较各自的申请路径。 |
| [复旦大学 · 数据智能实验室（DIL）](<https://dil.fudan.edu.cn/>) | 正文可读 | [成果锚点](<https://dil.fudan.edu.cn/#publications>) · 同页正文可读，锚点存在 | 按研究主题挑选代表作，完整书目通过站外入口补充。 |
| [复旦大学 · 可视分析与智能决策实验室（FDU-VIS）](<https://fduvis.net/>) | 正文可读 | [论文库](<https://fduvis.net/publications/>) · 正文可读 | 带题图的论文按年归档，成员、毕业生与奖项另有栏目。 |
| [复旦大学 · 自然语言处理实验室（FudanNLP）](<https://nlp.fudan.edu.cn/>) | 正文可读 | [2021 年论文](<https://nlp.fudan.edu.cn/28696/list.htm>) · 正文可读 | 在论文之外单列书籍与开源资源，观察四类研究方向如何引导浏览。 |
| [复旦大学 · 协同信息与系统实验室（CISL）](<https://cscw.fudan.edu.cn/>) | 正文可读，含未替换模板变量 | [实验室新闻](<https://cscw.fudan.edu.cn/sysxw/list.htm>) · 新闻条目可读，含未替换模板变量 | 看研究动态如何写成图文论文解读，以及招生消息如何标明硕博类别。 |
| [复旦大学 · 上海市智能信息处理重点实验室（IIPL）](<https://iipl.fudan.edu.cn/>) | 正文可读 | [科研进展](<https://iipl.fudan.edu.cn/45244/list.htm>) · 正文可读 | 从多层导航分别寻找团队、研究进展与面向外部的开放课题。 |
| [复旦大学 · 数字媒体实验室（DML）](<https://dml.fudan.edu.cn/>) | 正文可读 | [论文列表](<https://dml.fudan.edu.cn/lwlb/list.htm>) · 正文可读 | 首页并排呈现实验室简介、论文与师资，人员页再区分教师和学生。 |
| [复旦大学 · 软件工程实验室（CodeWisdom）](<http://www.se.fudan.edu.cn/>) | 正文可读 | [工具与基准](<https://fudanselab.github.io/>) · 团队另设的 GitHub Pages 工具站可读 | 主站展示方向和团队，团队另维护论文与工具，可比较两处入口。 |
| [复旦大学 · 计算神经科学与类脑智能教育部重点实验室](<https://cnbi.fudan.edu.cn/>) | 正文可读 | [平台首页](<https://cnbi.fudan.edu.cn/>) · 与首页同址 | 对照学术动态、开放课题与仪器共享，观察平台如何面向外部访客。 |
| [浙江大学 · REAL Lab](<https://zjureal.com/zh/>) | 正文可读 | [开源项目](<https://zjureal.com/zh/projects.html>) · 正文可读 | 从研究方向进入开源项目，再按需求选择论文、模型、代码或数据。 |
| [浙江大学 · Interactive Data Group（ZJUIDG）](<https://zjuidg.org/>) | 脚本页，未取得静态正文 | [论文锚点](<https://zjuidg.org/#publications>) · 静态正文为空，未核到论文锚点 | 观察研究主题图和合作者网络如何引导访客发现论文与演示。 另见[浙大 ZJUI · Wu Yingcai](<https://zjui.intl.zju.edu.cn/en/node/3411>)。 |
| [浙江大学 · 可视分析与智能研究组（ZJU VAI）](<https://zjuvai.cn/>) | 正文可读 | [论文库](<https://zjuvai.cn/publications/>) · 正文可读 | 从项目与报告进入成果库，按类型查找附有 PDF、代码或 DOI 的论文。 |
| [浙江大学 · 外场自主系统与计算实验室（FAST Lab）](<https://zju-fast-lab.github.io/>) | 正文可读 | [团队与子组](<https://zju-fast-lab.github.io/groups/>) · 正文可读 | 看使命、动态与重点工作如何分层，再看成员和子组在哪里出现。 |
| [浙江大学 · 智能创意与交互实验室（ICI Lab）](<https://icilab.cn/>) | 正文可读 | [论文库](<https://icilab.cn/publication/>) · 正文可读 | 项目用图文详情展开，成果页提供搜索、筛选和引用入口。 |
| [浙江大学 · 计算机辅助设计与图形系统全国重点实验室（CAD&CG）](<http://www.cad.zju.edu.cn/>) | 正文可读 | [实验室简介](<http://www.cad.zju.edu.cn/laboratory-introduction>) · 正文可读 | 看大型实验室怎样区分人才队伍、科研成果和面向校外的开放课题。 |
| [浙江大学 · NEXT Lab](<http://www.next.zju.edu.cn/>) | 正文可读 | [实验室简介](<http://www.next.zju.edu.cn/introduction>) · 正文可读 | 按三个设计方向组织研究，再为课程、成员和相册设置并列入口。 |
| [浙江大学 · 知识工程与知识系统团队（DSKE Lab）](<https://dske.zju.edu.cn/>) | 正文可读 | [近期成果](<https://dske.zju.edu.cn/publication/>) · 正文可读 | 从研究介绍与公开成果查找项目，并留意面向校内的链接。 |

<a id="group-5"></a>

### 中国科学技术大学与南京大学

| 团队或机构 | 首页复访 | 参考栏目及复访 | 值得看什么（前一轮） |
| --- | --- | --- | --- |
| [南京大学 · 机器学习与数据挖掘研究所 LAMDA](<https://www.lamda.nju.edu.cn/MainPage.ashx>) | 正文可读 | [历史论文](<https://www.lamda.nju.edu.cn/pub_hist.ashx>) · 正文可读 | 看访问学者、博士后和学生如何找到各自的联系途径，再对照数据与代码入口。 |
| [南京大学 · 智能图形与三维视觉研究组 Meta Graphics & 3D Vision Lab](<https://www.njumeta.com/>) | 正文可读 | [秋季宣讲会](<https://www.njumeta.com/index.php/2026/09/03/1361/.html>) · 正文可读 | 看三维研究示例如何引出方向、代表项目与应用，再接到课题宣讲。 |
| [南京大学 · 智能软件工程实验室 iSE Lab](<https://nju-ise-lab.github.io/>) | 正文可读 | [研究成果](<https://nju-ise-lab.github.io/research-results/>) · 正文可读 | 看每条论文如何同时标注主题、年份、会刊和 DOI，并连回组内作者。 |
| [南京大学 · MODELS 团队](<https://cs.nju.edu.cn/zhangtian/>) | 脚本页，未取得静态正文 | [英文入口](<https://cs.nju.edu.cn/zhangtian/?lang=en>) · 脚本页，未取得静态正文 | 看产业导师、学生年级、研究标签和招募说明如何排在同一团队页。 另见[南大计算机学院 · 张天](<https://cs.nju.edu.cn/c9/43/c2639a51523/page.htm>)。 |
| [南京大学 · 机器人智能与神经计算研究组 RINC](<https://ai.nju.edu.cn/rinc/index.html>) | 正文可读 | [联系与加入](<https://ai.nju.edu.cn/rinc/contact.html>) · 正文可读 | 看数据、神经网络、机器人三个方向的专页，以及申请人要准备的材料。 |
| [南京大学 · 分布式计算与并行处理实验室 DisLab](<https://dislab.nju.edu.cn/>) | 正文可读 | [学术论著](<https://dislab.nju.edu.cn/publications/>) · 正文可读 | 看论著如何按年筛选，并比较成果清单和首页招生消息的更新节奏。 |
| [南京大学 · PASA 大数据技术实验室](<https://pasa-bigdata.nju.edu.cn/>) | 正文可读 | [团队论著](<https://pasa-bigdata.nju.edu.cn/publish.html>) · 正文可读 | 看论文页的年份锚点，再观察密集首页如何引导读者找到获奖和研究进展。 |
| [南京大学 · 软件工程组 SEG](<https://seg.nju.edu.cn/index.action>) | 正文可读 | [论文清单](<https://seg.nju.edu.cn/publication.action>) · 正文可读 | 看年度论文档案与新闻、讲座分栏后，读者如何判断各栏更新到何时。 |
| [南京大学 · 大模型研究协同创新中心](<https://cs.nju.edu.cn/lm/>) | 正文可读 | [多模态小组](<https://cs.nju.edu.cn/lm/research/multimodal/index.html>) · 正文可读 | 看研究小组如何串联成员、研究介绍与代表文献，留意卡片日期的可信度。 |
| [中国科学技术大学 · USTC-AGI 研究组](<https://ustcagi.github.io/>) | 正文可读 | [论文库](<https://ustcagi.github.io/publication/>) · 正文可读 | 看首屏如何从研究问题引向代表论文，再从论文找到作者、代码或原文。 |
| [中国科学技术大学 · 数据智能实验室 Data Intelligence Lab](<https://di.ustc.edu.cn/main.htm>) | 仅见实验室名及动态、合作栏目标题 | [分年论文](<https://di.ustc.edu.cn/_upload/tpl/16/78/5752/template5752/papers.html>) · 正文可读 | 看在研项目如何交代资助、编号和起止时间，以及按年成果卡如何链接论文。 |
| [中国科学技术大学 · 视觉与多媒体研究组 VIM](<https://vim.ustc.edu.cn/>) | 同域跳转后正文可读 | [会议论文](<https://vim.ustc.edu.cn/ConferencePaper/list.htm>) · 正文可读 | 看论文、专利、数据如何分栏，留意新收录条目中尚待补齐的 DOI。 |
| [中国科学技术大学 · 智能网络与系统课题组 INT](<https://int-ustc.github.io/index.html>) | 正文可读 | [团队动态](<https://int-ustc.github.io/news.html>) · 正文可读 | 看合肥、苏州两地的联系与招生入口，以及研究组、设备和组内生活的分栏。 |
| [中国科学技术大学 · 下一代移动计算及数据创新实验室 LINKE](<https://linke.ustc.edu.cn/>) | 同域跳转后正文可读 | [合作研讨](<https://linke.ustc.edu.cn/2026/1008/c22165a755381/page.htm>) · 正文可读 | 看博士、硕士和本科实践如何分入口，并留意申请页面所引政策的年份。 |
| [中国科学技术大学 · 先进数据系统实验室 ADSL](<https://adsl.ustc.edu.cn/>) | 同域跳转后正文可读 | [研究课题](<https://adsl.ustc.edu.cn/yjkt/list.htm>) · 正文可读 | 看导师、学生和校友的分组，以及会议论文和期刊论文的独立清单。 |
| [中国科学技术大学 · 中科大机器人实验室](<https://ai.ustc.edu.cn/>) | 同域跳转后正文可读 | [科研方向](<https://ai.ustc.edu.cn/36418/list.htm>) · 正文可读 | 看代表机器人案例如何解释研究方向，再进入历年论文或竞赛记录。 |
| [中国科学技术大学 · 认知智能全国重点实验室](<https://cogskl.iflytek.com/>) | 正文可读 | [开放课题通知](<https://cogskl.iflytek.com/archives/3565>) · 正文可读 | 看新闻与通知如何并列，以及访客从首页找到年度开放课题公告的路径。 |
| [中国科学技术大学 · 知识与数据工程实验室 KDELab](<https://kdelab.ustc.edu.cn/>) | 正文可读 | [团队首页](<https://kdelab.ustc.edu.cn/>) · 与首页同址 | 看短首页如何从研究方向直接引到具体教师与有日期的论文录用消息。 |

<a id="group-6"></a>

### 中科院自动化所与计算所

| 团队或机构 | 首页复访 | 参考栏目及复访 | 值得看什么（前一轮） |
| --- | --- | --- | --- |
| [中科院自动化所 · 多模态人工智能系统全国重点实验室](<https://mais.ia.ac.cn/>) | 正文可读 | [开放课题指南](<https://mais.ia.ac.cn/info/146.html>) · 正文可读 | 看大型平台如何按职级列队伍，并以年度指南组织开放课题申请。 |
| [中科院自动化所 · 类脑认知智能团队 BrainCog Lab](<https://www.braincog.ai/>) | 正文可读 | [人员](<https://www.braincog.ai/people/>) · 可读两名人员及职务，部分职类仅见标题 | 看三个核心项目怎样用卡片直达项目站，再对照研究人员与学生的分组。 |
| [中科院自动化所 · 三维视觉研究组 3DV@CASIA](<https://www.3dv.ac.cn/>) | TLS 握手失败 | [招生指南](<https://www.3dv.ac.cn/recruit/>) · TLS 握手失败 | 看招生指南怎样区分申请对象，以及论文条目怎样提供 DOI 和代码入口。 另见[自动化所 · 申抒含](<https://ia.cas.cn/rcdw/yjy/202404/t20240422_7130949.html>)。 |
| [中科院自动化所 · 柔性控制机器人实验室 FCRL](<https://hilmr.github.io/CASIA-FCL/>) | 正文可读 | [研究成果](<https://hilmr.github.io/CASIA-FCL/research/>) · 正文可读 | 看研究页内的论文检索与 DOI，并比较正式研究内容与博客占位文案。 |
| [中科院自动化所 · 脑图谱与类脑智能实验室](<https://brain-ai.ia.ac.cn/>) | 自签名证书校验失败 | [通知详情](<https://brain-ai.ia.ac.cn/tzgg/202602/t20260203_823064.html>) · 自签名证书校验失败 | 看论坛报道如何交代学生的研究内容，作为队伍名录之外的阅读入口。 另见[自动化所 · 实验室介绍](<https://ia.cas.cn/jgsz/kyxt/brain/>)。 |
| [中科院自动化所 · 模式识别国家重点实验室 NLPR 旧站](<https://nlpr.ia.ac.cn/cn/>) | 同域跳转后正文可读 | [旧站栏目](<https://nlpr.ia.ac.cn/cn/folder/5.html>) · 正文可读 | 看旧站如何保存方向、团队与活动档案，对照重组后平台的现行入口。 |
| [中科院计算所 · 处理器芯片全国重点实验室 SKLP](<https://sklp.ict.ac.cn/>) | 正文可读 | [新闻详情](<https://sklp.ict.ac.cn/xwzx/202606/t20260603_840881.html>) · HTTP 404 | 看平台介绍、论文录用和开放课题如何同屏呈现，留意招聘条目的日期。 |
| [中科院计算所 · 智能算法安全全国重点实验室 KLAIS](<https://klais.ict.ac.cn/>) | 正文可读 | [研究进展](<https://klais.ict.ac.cn/kxyj/yjjz/>) · 正文可读 | 看大型平台如何把研究布局、分年论文、研究进展与招生招聘分层。 |
| [中科院计算所 · 中国科学院智能信息处理重点实验室 IIP](<https://iip.ict.ac.cn/>) | 正文可读 | [自然语言处理组](<https://iip.ict.ac.cn/yjtd/zryy/>) · 正文可读 | 看机构站如何引导访客进入具体研究组，再从人员资料识别组别与方向。 |
| [中科院计算所 · 视觉信息处理与学习研究组 VIPL](<https://vipl.ict.ac.cn/>) | 正文可读 | [工具发布](<https://vipl.ict.ac.cn/news/research/202609/t20260921_857821.html>) · 正文可读 | 看多研究小组怎样组织学生和校友，以及数据库、代码两类资源如何区分。 |
| [中科院计算所 · 自然语言处理研究组 ICT NLP](<https://nlp.ict.ac.cn/>) | 正文可读 | [人才招聘](<https://nlp.ict.ac.cn/rczp/>) · 正文可读 | 看科研新闻如何链接论文和代码，并与研究专题、在研项目形成不同入口。 |
| [中科院计算所 · 先进计算机系统研究中心 ACS](<https://acs.ict.ac.cn/>) | 正文可读 | [中心介绍](<https://acs.ict.ac.cn/zxgk/zxjs/>) · 正文可读 | 看中心概况如何解释下属实验室的分工，再把访客引到各自的团队站。 |
| [中科院计算所 · 存储系统组（数据系统实验室）](<https://acs.ict.ac.cn/storage/>) | 正文可读 | [研究论文](<https://acs.ict.ac.cn/storage/publications/>) · 正文可读 | 看早期研究组站如何并列论文、下载、讨论班与职位，并标明档案年代。 |
| [中科院计算所 · 刘宇航研究组](<https://liuyuhang.cc/>) | 正文可读 | [论文与文章](<https://liuyuhang.cc/publications.html>) · 有 81 条计数与筛选控件，未抽到论文题名 | 看十项代表作如何各用一句话解释研究，再通向会刊、全文和完整书目。 |
| [中科院计算所 · pFind Studio 研究团队](<https://pfind.ict.ac.cn/>) | 正文可读 | [招募](<https://pfind.ict.ac.cn/rt/>) · 正文可读 | 看首页用四项工具引出下载与应用案例，研究产出也能按软件浏览。 |

<a id="group-7"></a>

### 其他 985 京津

| 团队或机构 | 首页复访 | 参考栏目及复访 | 值得看什么（前一轮） |
| --- | --- | --- | --- |
| [中国人民大学 · AI Box 小组](<https://aibox.ruc.edu.cn/>) | 正文可读 | [人员介绍](<https://aibox.ruc.edu.cn/ryjs/index.htm>) · 正文可读 | 看成员如何按培养阶段呈现，以及校友条目如何交代毕业去向。 |
| [北京航空航天大学 · 人机交互实验室](<https://haptic.buaa.edu.cn/>) | 正文可读 | [论文与专利](<https://haptic.buaa.edu.cn/publications.html>) · 正文可读 | 看研究主题怎样连到项目详情，成果页又如何用方向、年份和 DOI 找论文。 |
| [北京理工大学 · PIE Lab（感知、交互与具身智能）](<https://pie-lab.cn/>) | 脚本页，未取得静态正文 | [发表论文](<https://pie-lab.cn/publication>) · 请求超时 | 看三条研究主线怎样在首屏展开，再从论文卡进入项目、代码或预印本。 另见[北理工计算机学院 · 梁玮](<https://cs.bit.edu.cn/szdw/jsml/bssds/8b9943e7a8984a65a3ba3c3e6b3b161b.htm>)。 |
| [北京理工大学 · Graph Data Intelligence Lab（GDI Lab）](<https://gdilab.cn/>) | 正文可读 | [联系与加入](<https://gdilab.cn/contact/>) · 正文可读 | 看联系页如何区分各学历阶段的加入渠道，再对照首页精选论文的资源入口。 |
| [中国农业大学 · 国家数字渔业创新中心](<https://zhyyyjy.cau.edu.cn/col/col55222/>) | 正文可读 | [研究院综合站](<https://zhyyyjy.cau.edu.cn/>) · 上级研究院综合首页可读 | 看综合平台怎样给单个创新中心设置入口，并把研究成果和开放数据并列。 |
| [北京师范大学 · 智能技术与教育应用教育部工程研究中心](<https://aiedu.bnu.edu.cn/>) | 正文可读 | [评测报道](<https://aiedu.bnu.edu.cn/xwtz/xwdt/d0bfffad842e4dbf9fc43f7d90d5a62d.html>) · 正文可读 | 看评测报道如何用任务、结果和图表讲清工程案例，再连回中心研究内容。 |
| [中央民族大学 · 民族语言智能分析与安全治理教育部重点实验室](<https://mzyy.muc.edu.cn/>) | 正文可读 | [科研成果](<https://mzyy.muc.edu.cn/kxyj/kycg.htm>) · 正文可读 | 看开放资助与合作制度的呈现方式，并观察团队概述能否帮助识别具体成员。 |
| [南开大学 · 计算机视觉实验室（Nankai CV Lab）](<https://cv.nankai.edu.cn/>) | 正文可读 | [团队首页](<https://cv.nankai.edu.cn/>) · 与首页同址 | 看导师长首页怎样容纳成果与组员，并给不同申请人说明所需材料。 |
| [天津大学 · 机器学习与数据挖掘实验室（TJU ML/DM）](<https://ml-dm-tju.pages.dev/>) | 脚本页，未取得静态正文 | [论文库](<https://ml-dm-tju.pages.dev/publications>) · 脚本页，未取得静态正文 | 看分年论文清单如何搭配筛选、趋势图和词云，以及成果页的招生入口。 另见[天津大学智能与计算学部 · 科研团队](<https://cic.tju.edu.cn/kxyj/kytd.htm>)。 |

<a id="group-8"></a>

### 其他 985 东北与山东

| 团队或机构 | 首页复访 | 参考栏目及复访 | 值得看什么（前一轮） |
| --- | --- | --- | --- |
| [哈尔滨工业大学 · HIT-SCIR 社会计算与交互机器人研究中心](<https://ir.hit.edu.cn/main.htm>) | 正文可读 | [技术资源](<https://ir.hit.edu.cn/19594/list.htm>) · 正文可读 | 看中心如何区分论文、技术资源与可试用的演示，并回链旗下研究组。 |
| [哈尔滨工业大学 · 机器人技术与系统全国重点实验室](<https://robot.hit.edu.cn/>) | 正文可读 | [科研进展](<https://robot.hit.edu.cn/2018nkyxmqk/list.htm>) · 正文可读 | 看研究方向、科研进展与固定人员的层级，以及开放课题通知的办理指引。 |
| [山东大学 · GAI Lab 通用智能实验室](<https://gail.sdu.edu.cn/>) | 正文可读 | [2026 年论文](<https://gail.sdu.edu.cn/lw1/a2026.htm>) · 正文可读 | 看大型团队如何区分合作专家、在校生、毕业生，并用年度导航组织论文。 |
| [山东大学 · IGIP 智能图形图像处理实验室](<https://www.igiplab.com/>) | 正文可读 | [智慧医疗子组](<https://www.igiplab.com/groups/1>) · 正文可读 | 看首页新闻怎样引向三个研究团队，再从具体论文访问作者、代码或项目。 |
| [大连理工大学 · Super Vision Perception Lab 超视觉感知实验室](<https://hypersight3d.github.io/>) | 正文可读 | [团队首页](<https://hypersight3d.github.io/>) · 与首页同址 | 看三位导师如何在同一长页介绍方向与项目，代表作如何连到出版社原文。 |
| [东北大学 · NEU–ModelBest 数据智能联合实验室](<https://neuir.github.io/>) | 正文可读 | [开源项目](<https://neuir.github.io/projects/>) · 正文可读 | 看亮点论文的图卡、开源项目入口，以及加入页如何写清材料和收件人。 |
| [吉林大学 · JLU-ICS 智能计算与系统实验室](<https://jlu-ics.github.io/>) | 脚本页，未取得静态正文 | [学术成果](<https://jlu-ics.github.io/publications/>) · 脚本页，未取得静态正文 | 看关于页怎样合并方向、导师与招募，再从独立新闻归档找到详细报道。 另见[吉大计算机学院 · 胡俊成](<https://ccst.jlu.edu.cn/info/1359/18744.htm>)。 |
| [中国海洋大学 · POVA 浮游观测与视觉分析课题组](<https://yuezunli.github.io/planktongroup/>) | 正文可读 | [MPT 项目仓库](<https://github.com/OUC-POVA/MPT>) · GitHub 项目资料可读 | 看真实监测仪与分析图如何说明研究场景，再引向论文和开放数据集。 |

<a id="group-9"></a>

### 其他 985 华东与华南

| 团队或机构 | 首页复访 | 参考栏目及复访 | 值得看什么（前一轮） |
| --- | --- | --- | --- |
| [同济大学 · 智能大数据可视化实验室 iDVX Lab](<https://idvxlab.com/>) | 正文可读 | [发表论文](<https://idvxlab.com/publication.html>) · 正文可读 | 看双语主题卡如何说明研究，再从可视化成果访问论文、代码与交互演示。 |
| [同济大学 · 具身感知与智能计算实验室 EPIC Lab](<https://tongji-epic.github.io/>) | 正文可读 | [学术论文](<https://tongji-epic.github.io/publications.html>) · 正文可读 | 看首页研究图谱怎样引向成果，成员名单怎样交代年级、学位和学校。 |
| [华东师范大学 · 推理、智能体与对齐实验室 RAIL Lab](<https://ecnu-rail.github.io/>) | 正文可读 | [发表论文](<https://ecnu-rail.github.io/publications.html>) · 正文可读 | 看论文缩略图与资源链接的组合，以及招募页怎样描述申请对象与支持条件。 |
| [东南大学 · 模式学习与挖掘实验室 PALM Lab](<https://aiia.seu.edu.cn/palm/>) | 正文可读 | [招生说明](<https://aiia.seu.edu.cn/palm/2026/0527/c68597a569220/page.htm>) · 正文可读 | 看招生表怎样按导师、对象、院系和方向列项，并衔接独立报名入口。 |
| [厦门大学 · 媒体分析与计算实验室 MAC](<https://mac.xmu.edu.cn/>) | 正文可读 | [最新资讯](<https://mac.xmu.edu.cn/news.htm>) · 正文可读 | 看研究方向如何分专题解释，以及招募和论文接收通告如何出现在新闻里。 |
| [中山大学 · 人机物智能融合实验室 SYSU-HCP Lab](<https://www.sysu-hcp.net/>) | 正文可读 | [计算机视觉项目](<https://www.sysu-hcp.net/projects/cv/index.html>) · 正文可读 | 看项目怎样分方向，新闻怎样分成果、活动与报告，再对照成员身份分类。 |
| [华南理工大学 · 人本智能实验室 HCC](<https://scuthcc.top/>) | 正文可读 | [论文成果](<https://scuthcc.top/index.php/publication/>) · 正文可读 | 看论文与专利如何交代时间，并对照双语导航中的项目、成员与加入入口。 |

<a id="group-10"></a>

### 其他 985 华中

| 团队或机构 | 首页复访 | 参考栏目及复访 | 值得看什么（前一轮） |
| --- | --- | --- | --- |
| [武汉大学 · GPCV 摄影测量与计算机视觉课题组](<https://gpcv.whu.edu.cn/>) | 正文可读 | [加入我们](<https://gpcv.whu.edu.cn/contact.html>) · 正文可读 | 看带预览的论文与数据入口，以及申请页如何说明需要的材料和后续流程。 |
| [武汉大学 · CVEO 计算机视觉与地球观测课题组](<https://www.whu-cveo.com/>) | 正文可读 | [科研成果](<https://www.whu-cveo.com/research/>) · 正文可读 | 看论文、专利和软著如何分组，再观察年份筛选与 DOI、代码链接的组合。 |
| [华中科技大学 · HUST Vision Lab](<https://hustvl.github.io/>) | 正文可读 | [研究与论文](<https://hustvl.github.io/research/>) · 正文可读 | 看分年论文与文本搜索如何并用，以及条目如何引向代码与论文原文。 |
| [湖南大学 · ShapeLab](<https://shapelab-hnu.github.io/>) | 正文可读 | [成员](<https://shapelab-hnu.github.io/people/>) · 正文可读 | 看成员条目如何交代中英文姓名与身份，再从加入页查找邮件材料要求。 |
| [中南大学 · 智能网络与协同计算课题组 AINetLab](<https://ainetlab.net/>) | 正文可读 | [学术站人物图谱](<https://academic.ainetlab.net/>) · 正文可读 | 看人物关系图谱怎样连到学者档案，并比较图谱与传统学术页面的入口层级。 |
| [国防科技大学 · 科学智能与视觉智能实验室 AI for Science & Visual Intelligence](<https://ai-4-science.com/>) | 正文可读 | [发表论文](<https://ai-4-science.com/publications.html>) · 正文可读 | 看代表论文如何用简述解释工作，并附项目、代码与可复制的引用信息。 |
| [国防科技大学 · SAW Lab（SeekAnyWhere）](<https://nudt-sawlab.github.io/zh/>) | 正文可读 | [英文首页](<https://nudt-sawlab.github.io/>) · 正文可读 | 看双语长页怎样安排招募、年度动态和图文论文，观察人员信息的位置。 |

<a id="group-11"></a>

### 其他 985 西部

| 团队或机构 | 首页复访 | 参考栏目及复访 | 值得看什么（前一轮） |
| --- | --- | --- | --- |
| [四川大学 · XLearning Lab](<https://xlearning-lab.com/>) | 正文可读 | [论文库](<https://xlearning-lab.com/publications/>) · 正文可读 | 看首页论文卡如何概括方向，再从成果条目进入组内作者、图形摘要与代码。 |
| [四川大学 · 视觉计算实验室（SCUVIS）](<https://scuvis.org/>) | 正文可读 | [负责人主页](<https://scuvis.org/zhumin/>) · 同域负责人资料可读 | 看动态归档如何记录论文研读和学术交流，再到负责人页查找近期项目。 |
| [西北工业大学 · 音频语音与语言处理实验室（ASLP@NPU）](<https://www.npu-aslp.org/>) | 脚本页，未取得静态正文 | [负责人论文库](<https://lxie.npu-aslp.org/publications/>) · 负责人独立子站论文可读 | 看团队研究方向如何衔接负责人论文档案，并对照双语导航与联系入口。 |
| [西北工业大学 · 视觉智能研究组（Vision Intelligence Research Group）](<https://vision-intelligence.com.cn/>) | 正文可读 | [论文库](<https://vision-intelligence.com.cn/pages/publications.html>) · 正文可读 | 看成果条目怎样附代码与论文，留意加入菜单实际把访客带到哪一页。 |
| [电子科技大学 · 成像探测与智能感知实验室（IDIPLab）](<https://idiplab.uestc.cn/>) | 正文可读 | [分年论文目录](<https://idiplab.uestc.cn/querybycategory?id=3&page=1&pid=3>) · 列出分年论文入口，页面标题为“通知公告” | 看研究项目、论文、知识产权和奖项如何分组，并观察一级导航的入口数量。 |
| [西安交通大学 · NetVerify](<https://xjtu-netverify.github.io/>) | 正文可读 | [论文库](<https://xjtu-netverify.github.io/papers/>) · 正文可读 | 看单项成果怎样汇集论文、报告、视频、源码与项目页，支持多种阅读路径。 |
| [重庆大学 · 艾斌课题组（智能微纳传感系统）](<https://ailabcqu.com/>) | 脚本页，未取得静态正文 | [原报告栏目](<https://www.ailabcqu.com/page105>) · 脚本页，未取得静态正文 | 看传感器与智能信息处理团队怎样组织研究布局、代表成果与加入路径。 另见[重庆大学 · 艾斌](<https://faculty.cqu.edu.cn/ai/>)。 |
| [兰州大学 · 关永吉课题组（Guan Group）](<https://www.guan-group.com/>) | 正文可读 | [发表论文](<https://www.guan-group.com/publications-zh.html>) · 正文可读 | 看中英切换、在读与毕业成员的分组，以及分年论文中的 DOI 入口。 |
| [西北农林科技大学 · 智能农业装备与技术实验室（ORIET）](<https://oriet.nwafu.edu.cn/>) | 正文可读 | [研究进展](<https://oriet.nwafu.edu.cn/xwdt/xsdt/25e2e68940f34ba3ac7e7551fe364e8a.htm>) · 正文可读 | 看应用型团队如何并列课题、师生与合作单位，并以期刊引文展示成果。 |
