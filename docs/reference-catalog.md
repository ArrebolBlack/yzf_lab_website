# 实验室网站设计参考目录

**2026 年 12 月 1 日 · 供产品评审、页面设计和开发使用**

第一次讨论首页，建议依次看上海交大 DENG 的首屏、浙大 REAL 的研究方向、北大 LIKE 的论文库、复旦 FVL 的加入页。沿途可以想一想，访客从了解实验室到找到一篇论文，或决定联系团队，分别需要哪些信息？[DENG 首页](https://sjtu-deng-lab.github.io/) · [REAL 研究](https://zjureal.com/zh/research.html) · [LIKE 论文](https://likelabpku.github.io/publications.html) · [FVL 加入](https://fvl.fudan.edu.cn/joinus.html)

| 想查什么 | 去哪里 |
| --- | --- |
| 按学校或地区找某个团队，打开首页与栏目 | [138 个团队与平台逐站目录及本轮访问记录](reference-sites.md) |
| 查学校归属、初筛依据、六维得分、移动端和访问限制 | [首轮调研原始报告](lab-homepage-benchmark.md)，含 49 条机构入口和 67 站的完整评分 |
| 讨论首页、成员、论文、动态等页面的设计 | 看下列六节。每行将页面观察和本项目的产品判断分开 |
| 查看首版建议采用哪些规则、后台要做什么、如何验收 | [实验室网站需求与设计 v0.1](requirements-and-design.md) |

<a id="home"></a>

## 1. 首页如何解释实验室

| 参考站与直达页面 | 到页面上具体看什么 | 对本项目的取舍 |
| --- | --- | --- |
| 上海交大计算机学院 · [DENG 首页](https://sjtu-deng-lab.github.io/) · [全量论文](https://sjtu-deng-lab.github.io/publications/) | 单位、研究主张、“研究”和“加入”入口在首屏。精选卡把一句贡献、会刊及实际资源放在一起，之后进入动态 | 用真实名称、研究主张和两个行动入口构成首屏。首页解释少量代表作，找某一篇的访客可直接进论文库 |
| 清华人工智能学院 · [MEOW 研究](https://aptx4869lm.github.io/#research) · [精选成果](https://aptx4869lm.github.io/#publications) · [成员](https://aptx4869lm.github.io/#students) | PI 与团队共站，通过锚点从短研究主张到成果和学生 | 借鉴少量方向配简明解释。实验室简介统一使用团队口吻，主持人履历放个人页 |
| 中国科大 · [USTC-AGI 首页](https://ustcagi.github.io/) · [研究方向](https://ustcagi.github.io/research/) · [开源项目](https://ustcagi.github.io/open-source/) | 方向页解释研究问题，项目页给实际工具或仓库。论文和首页新闻的更新节奏不同 | 首页“最新动态”和“论文”各自取数，允许近期论文比近期新闻更新 |
| 中科院计算所 · [刘宇航组代表作](https://liuyuhang.cc/#selected) · [论文库](https://liuyuhang.cc/publications.html) | 多项工作串在同一研究问题下，每项说明这一步取得什么进展。另有可检索的全库 | 首页代表作由操作员挑选，成果新旧之外，还可以表达研究的连续性 |

<a id="research"></a>

## 2. 研究方向、项目与资源

| 参考站与直达页面 | 到页面上具体看什么 | 对本项目的取舍 |
| --- | --- | --- |
| 清华交叉信息研究院 · [DI Lab 研究](https://people.iiis.tsinghua.edu.cn/~dilab/research.html) | 在同一方向下先说明现有局限、提出具体问题，再列代表文献 | 给方向介绍一个写作模板，鼓励撰写“问题、做法、代表成果”三段内容 |
| 浙江大学 · [REAL 研究](https://zjureal.com/zh/research.html) · [项目卡](https://zjureal.com/zh/projects.html) | 研究页串联方向与代表工作。同一项目可有主页、论文、代码、模型、数据等不同入口 | 给成果记录增加可选资源。某项资源存在时再展示相应按钮 |
| 上海交大人工智能学院 · [ReThinkLab 项目](https://thinklab.sjtu.edu.cn/projects-rethinklab-20260823.html) | 合作案例和科研项目可采用不同的资料粒度。科研项目列题名、角色、项目编号和执行年限 | 首版通过方向和外部项目页承载材料。有持续维护的项目清单时，再设计项目实体 |
| 北京航空航天大学 · [人机交互实验室项目实例](https://haptic.buaa.edu.cn/projects/buaa-xingye-leather-haptics.html) | 项目详情把研究目标、路线、已有进展与预期产出分段，有相关报道入口 | 研究介绍用短段落区分已完成与计划内容，图注解释图与工作的关系 |
| 中科院自动化所 · [BrainCog 项目入口](https://www.braincog.ai/) | 多个项目在团队首页各有简介和实际资源入口，可直接进入具体项目 | 外部工具或数据已有维护者时，保留简短说明和权威链接即可 |
| 南京大学 · [LAMDA 数据与代码](https://www.lamda.nju.edu.cn/Data.ashx) · [按年查论文](https://www.lamda.nju.edu.cn/Pub.ashx) | 历年数据、软件和论文各有可重访的入口，数据与代码条目附用途。站点正式缩写为 LAMDA | 给论文、成员和动态稳定地址。资源积累较多后再增加独立目录。本轮部分网页抓取超时，经另一条直连路径读到正文 |

<a id="people"></a>

## 3. 成员、校友与学术署名

| 参考站与直达页面 | 到页面上具体看什么 | 对本项目的取舍 |
| --- | --- | --- |
| 复旦大学 · [FVL 成员](https://fvl.fudan.edu.cn/people.html) | 教师、在读博士和硕士、已毕业博士和硕士分开。在读看入学年，毕业生看毕业年 | “角色”“在组状态”“入组年”“离组年”分别存储。转校友在原记录上完成 |
| 山东大学 · [GAI 成员导航](https://gail.sdu.edu.cn/cy/fzr.htm) · [毕业生](https://gail.sdu.edu.cn/cy/bys.htm) | 身份类别清楚，校友按届展示，部分校友有去向 | 去向作为可选字段，得到本人确认再展示。人数少的组也能以文字名单呈现 |
| 上海交大计算机学院 · [IPADS 成员](https://ipads.sjtu.edu.cn/zh/members/) · [教师详情实例](https://ipads.sjtu.edu.cn/zh/pub/members/rong_chen/) | 从成员卡进入具体研究者，简介、研究兴趣和申请信息可以在同一阅读路径上找到 | 个人页保留稳定地址，给出研究方向、关联成果和公共联系入口 |
| 北京大学智能学院 · [ZERO Lab 论文](https://zero-lab-pku.github.io/publication/) · [成员详情实例](https://zero-lab-pku.github.io/personwise/liyikang/) | 从论文作者可进入成员档案，查看其研究兴趣和成果 | 论文作者行支持关联成员。外部合作者或暂未公开个人页的作者，用原署名展示 |

<a id="papers"></a>

## 4. 论文列表、详情与发现

| 参考站与直达页面 | 到页面上具体看什么 | 对本项目的取舍 |
| --- | --- | --- |
| 北京大学计算机学院 · [LIKE 论文库](https://likelabpku.github.io/publications.html) | 搜题名、作者和会刊，可按年份和发表阶段筛选，空结果有清除入口。论文、代码、项目和 BibTeX 各有合适去处 | 首版做关键词、年份和可分享的结果，保留发表阶段、可选资源与原作者顺序。批量导出排后 |
| 清华计算机系 · [CRAFT 论文库](https://craft.cs.tsinghua.edu.cn/publication/) · [单篇实例](https://craft.cs.tsinghua.edu.cn/publication/look-before-you-leap-precision-instruction-supply-via-smartscout/) | 单篇有可点作者、时间、摘要和 DOI。读者能直接分享这一篇 | 列表用于发现，详情用于引用、看资料、找作者。原文和代码链接在列表上也可直接点开 |
| 浙江大学 · [IDG 成果](https://zjuidg.org/#publications) · [合作者网络](https://zjuidg.org/#network) | 成果可搜、可按主题与年份探索。图形化的研究关系与该组方向一致。页面主体需浏览器执行脚本 | 首版用可检索的文字列表保证基本查找体验。若将来有足够成果和持续维护的人，再验证关系图能否帮助发现内容 |

<a id="news-join"></a>

## 5. 动态、归档、加入与联系

| 参考站与直达页面 | 到页面上具体看什么 | 对本项目的取舍 |
| --- | --- | --- |
| 上海交大 · [DENG 动态归档](https://sjtu-deng-lab.github.io/news/) · [IPADS 新闻](https://ipads.sjtu.edu.cn/zh/news/) | 前者的短消息可直接给论文入口。后者在日期旁标明消息与论文发表、学术报告或获奖等哪类事件有关 | 支持简讯以及可选关联论文，从同一条动态生成首页摘录和历史列表 |
| 武汉大学 · [GPCV 动态](https://gpcv.whu.edu.cn/news.html) · [加入与联系](https://gpcv.whu.edu.cn/contact.html) | 归档可按年份直达。申请者在一页内能找到意向类别、所需材料和投递渠道 | 普通小组先用一页加入说明，按人群分段。年份筛选承接历史动态 |
| 复旦大学 · [FVL 加入](https://fvl.fudan.edu.cn/joinus.html) · [新闻](https://fvl.fudan.edu.cn/news.html) | 招募入口区分博士后、硕博和本科生。新闻列表可翻页查看历史消息 | 当不同身份的要求不同，分别写清适用对象和材料。外部报道可链接，同时保留站内可读摘要 |
| 山东大学 · [GAI 招生公告](https://gail.sdu.edu.cn/zsgg.htm)。上海交大 · [DENG 加入](https://sjtu-deng-lab.github.io/contact/) | 申请人可以照着材料清单和邮件标题办理。带年度的公告还有有效期问题 | 公开当前状态和接收渠道，过期岗位收起投递动作，同时保留实验室一般联系方式 |

## 6. 后台和交接有什么公开依据

北大 DAIR 公开的后端说明列出了成员、论文、动态和上传资料的管理，以及数据库备份机制。说明写到了上传目录与数据库分别持久化。这个例子提醒我们，交付时应试着恢复一条带图的记录，再检查其在院外访客所见页面上的效果。这里核对的是团队发布的技术说明。实际后台的表单体验、权限设置和备份执行情况需另行测试。[DAIR 后端说明](https://github.com/PKU-DAIR/DAIR_Portal_BE#readme)

“操作员能发布什么、点错怎样恢复、是否要开发者介入”来自本实验室的维护需求。用新操作员完成三类真实任务的结果验收，详见[需求与设计第 5、7 节](requirements-and-design.md)。

## 产品评审时可以现场走的三条路径

1. **扮演申请人。** 从 DENG 首页找一个感兴趣的方向，再到 FVL 的加入页选择自己的身份。记下作决定所需的最少信息，核对自己实验室是否能提供这些资料。[DENG 首页](https://sjtu-deng-lab.github.io/) · [FVL 加入](https://fvl.fudan.edu.cn/joinus.html)
2. **扮演同行。** 在 LIKE 用作者名字找一篇论文，然后对照 CRAFT 的单篇结构，检查从一条分享链接能否找到原文、作者和研究背景。[LIKE 论文](https://likelabpku.github.io/publications.html) · [CRAFT 论文实例](https://craft.cs.tsinghua.edu.cn/publication/look-before-you-leap-precision-instruction-supply-via-smartscout/)
3. **扮演下一届操作员。** 拿一名毕业生和他署名的一篇论文作例子，在纸上标出哪些地方会变化。对照 FVL 的在读和毕业分组以及 ZERO 的作者关系，核对“改一次成员身份，保留论文署名与旧链接”的规则。[FVL 成员](https://fvl.fudan.edu.cn/people.html) · [ZERO 作者详情](https://zero-lab-pku.github.io/personwise/liyikang/)
