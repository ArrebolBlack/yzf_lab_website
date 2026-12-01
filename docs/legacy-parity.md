# 北大脑启发实验室旧站功能对照

旧站取证日期为 2026 年 12 月 1 日。核对了线上页面、运行脚本、语言包和公开仓库，并用 Chrome 复现论文筛选、图片放大、解读筛选、手机菜单和跨页偏好。旧站站点地图列出 47 个地址，域名写成 `hcypkumain.github.io`。将其中路径放在实际域名上逐页读取，得到首页、7 个栏目页、26 个成员页、3 个解读详情和 10 个数据集详情。另核对了旧别名 `/projects/` 和 404 页。[旧站](https://brain-inspired-lab.github.io/) · [站点地图](https://brain-inspired-lab.github.io/sitemap.xml) · [旧站源码快照](https://github.com/brain-inspired-lab/brain-inspired-lab.github.io/tree/d1fc3b59a948fcd3c33b9af2a3f04b86b97447d6)

## 页面与访客入口

下表的“新版对应”按访客要找的内容归类。新版实际通过的地址、测试和例外见文末的验收记录。

| 旧站实际可走的路径 | 核对内容 | 新版对应 |
| --- | --- | --- |
| [首页](https://brain-inspired-lab.github.io/) → 方向、解读、论文、团队、加入 | 两组各 3 张图的轮播，2 篇精选论文，团队合照和 3 个资助标识。方向轮播展示研究问题；解读轮播每项进相应文章；精选论文直接到原文。合照和成员按钮到 Team，加入按钮到 Apply。简介中的导师及所属研究院可点 | 首页的研究、代表作、解读、团队、资助与联系入口 |
| [Team](https://brain-inspired-lab.github.io/team/) → 人物卡 → 个人页 → Team | 负责人 1 人、在组 17 人、毕业 7 人，共 25 张目录卡。站点地图还收录第 26 个个人页黄铁军教授，可用旧地址直达。Team 页另有申请入口 | 成员目录、分组、每人独立详情、履历内链接及招募入口 |
| [Papers](https://brain-inspired-lab.github.io/papers/) → 论文、代码或缩略图 | 86 篇，按年、会刊、主题组合筛选。每项有图片、原署名、年份、刊物与主题。86 个题名和同一行的 PDF 链接目标一致。只有 1 条开放代码链接，其余为禁用的 Code 文字。底部可到 Recent work | 论文库、过滤、原文、可用代码、图片预览及解读 |
| [Recent work](https://brain-inspired-lab.github.io/recent-work/) → 主题 → 标题或图 → 解读 | 7 个主题筛 3 篇中英解读，每条含摘要与图。可清除筛选；列表尾可回全部论文。详情含文献引用、原文、背景、创新点、方法、代表性结果及配图 | 研究解读列表、标签过滤、详情及论文交叉链接 |
| [Teaching](https://brain-inspired-lab.github.io/education/) → 课程 | 4 门课均有独立标题锚点、课程图片、学期、介绍和概览表。四张图片在旧站都链接到 Team | 教学栏目、课程元信息与图文 |
| [Apply](https://brain-inspired-lab.github.io/apply/) → 博士、博士后、暑期机会 | 博士包括 5 组问答；导师、近期论文、学院招生、北大招生政策和暑期项目均有链接。申请由访客通过老师或校方渠道完成 | 招募说明、材料、期限、导师及官方入口 |
| [Contact](https://brain-inspired-lab.github.io/contact/) → 邮件、地址、地图 | 理科二号楼 2728 室，北京大学燕园校区，北京 100871。正文邮箱与全站页脚邮箱不同；两张照片分别展示理科二号楼和燕园校园 | 联系与来访、两类邮箱、地理位置、照片 |
| [历史动态](https://brain-inspired-lab.github.io/news/) → 早期新闻 | 该地址可直达，当前主导航未列出。有 1 条黄铁军谈智源研究院的采访，标注 2025-05-21，正文为英语，另链 SpikeCV | 历史动态及往期新闻入口 |
| [Projects 别名](https://brain-inspired-lab.github.io/projects/) 与 [数据集举例](https://brain-inspired-lab.github.io/project/spift-spikingly-flying-things/) | 复数 `/projects/` 通过 meta refresh 和 JavaScript 跳解读列表。单数 `/project/{slug}/` 的 10 页都可直达，均有独立的双语数据说明及图片或 GIF。各页面包屑指向复数地址 | 历史解读入口及 10 个独立数据集详情 |

## 全站控件和双语

- 首页主导航含 Team、Papers、Recent work、Teaching、Apply、Contact；内页另有 Home，站名可回首页。旧站在宽度 900 px 及以下使用可展开的手机菜单。页脚的图标依次链接维护邮箱 `hcypkuwork@pku.edu.cn`、维护者 GitHub，北京大学标识也可点。[首页](https://brain-inspired-lab.github.io/) · [维护者 GitHub](https://github.com/hcypkuwork) · [北京大学](https://www.pku.edu.cn/)
- 日夜模式首访跟随系统，手动选择保存在浏览器。点击国旗在同一地址切换中文和英语，初始值为英语，刷新、换页仍保留选择。两种语言各有 338 个词条，另有直接写在页面中的中英文段落；导航、课程说明、申请问答、地址、解读与数据集正文均有双语来源。论文原题及引用、论文筛选框的提示保持英语。历史动态切换语言时导航和栏目名变化，采访正文仍为英语。[语言包](https://brain-inspired-lab.github.io/assets/lang.json) · [主题开关脚本](https://brain-inspired-lab.github.io/_scripts/dark-mode.js)
- 两个首页轮播均可用前后按钮、圆点和触屏滑动切换，也会按 8 秒间隔自动轮换，指针悬停暂停。主内容里的方向图 3 张、解读图 3 张、团队照 1 张、资助图 3 张，10 个图片地址均返回 HTTP 200。资助图依次为 NERC V²T 标识、北京大学计算机学院、北京大学人工智能研究院，旧站将它们作为静态图片展示。[首页](https://brain-inspired-lab.github.io/) · [轮播脚本](https://brain-inspired-lab.github.io/_scripts/carousel.js)
- 旧站载入 `site-search.js`，检查 47 个页面及 404 页，没有找到连接该脚本的全站搜索表单。可实际操作的是 Papers 的页内搜索框和筛选器，以及 Recent work 的主题筛选。404 页有返回首页与联系页的入口。[页内搜索脚本](https://brain-inspired-lab.github.io/_scripts/search.js) · [全站搜索脚本](https://brain-inspired-lab.github.io/_scripts/site-search.js) · [旧 404 页](https://brain-inspired-lab.github.io/404.html)

## 成员、论文与研究解读

成员目录里的个人链接使用 `/members/{slug}.html`，部分站内链接也使用无扩展名的形式。用黄铁军和余肇飞分别核对，两种形式均可打开。个人页有目录面包屑、照片、身份、教育经历和简介，按人提供 Email、主页、GitHub 或 Google Scholar。余肇飞的 `#research-program` 展示 7 项研究项目，包括角色、时间和资助来源。黄铁军页也有职务、机构、简介、教育及学术链接。陈康与何纯宇页面的原始 HTML 含导师链接，初始化中英语言包后简介被替换，两个语言版本均没有该链接。旧个人页未呈现按成员筛论文的控件。[团队](https://brain-inspired-lab.github.io/team/) · [何纯宇个人页](https://brain-inspired-lab.github.io/members/chunyu-he.html) · [黄铁军](https://brain-inspired-lab.github.io/members/tiejun-huang) · [余肇飞的研究项目](https://brain-inspired-lab.github.io/members/zhaofei-yu.html#research-program)

86 篇论文的年份分布为 2026 年 5 篇、2025 年 18 篇、2024 年 24 篇、2023 年 16 篇、2022 年 16 篇、2021 年 7 篇。共有 27 个会刊选项，4 类主题分别为脉冲神经网络 42 篇、神经形态相机 23 篇、视网膜编解码 18 篇、其他 3 篇。86 个卡片均提供放大入口，打开后可用关闭按钮、背景或 Escape 退出。逐个解码确认，有 84 张可用论文图。J-52 的图像地址返回 HTTP 200，正文只有两个换行字节；J-34 使用通用占位图。[论文库](https://brain-inspired-lab.github.io/papers/) · [筛选和图片脚本](https://brain-inspired-lab.github.io/_scripts/publication-filters.js) · [旧站可点击的代码库](https://github.com/faizwh/H-MT)

旧论文搜索框输入 `PredNext` 后地址出现 `?search=PredNext`，86 条仍全部可见。输入不会匹配任何条目的字符串，提示显示 0/0，页面仍有 86 条。脚本选择的元素类名与实际卡片不一致。年份、会刊、主题三个下拉框可正常交叉筛选，例如 2026 + ICLR + Others 返回 1 篇；清除筛选可还原，下拉框状态未写入分享地址。[带关键词的旧论文页](https://brain-inspired-lab.github.io/papers/?search=PredNext) · [搜索脚本](https://brain-inspired-lab.github.io/_scripts/search.js)

研究解读的 7 个主题为脉冲神经网络、脉冲相机、强化学习、神经形态计算、高斯泼溅、批归一化、三维重建。点击“强化学习”后 3 篇减为 1 篇，清除后恢复 3 篇，地址不变。标签静态链接指向旧配置的另一个域名，复制该链接可能遇到 404。下表中的年份来自被解读论文。解读页未公开文章发布日期，源码 front matter 和数据文件也无日期字段。站点地图的统一更新时间无法确定文章首发时间。[解读列表](https://brain-inspired-lab.github.io/recent-work/) · [三篇文章源码](https://github.com/brain-inspired-lab/brain-inspired-lab.github.io/tree/d1fc3b59a948fcd3c33b9af2a3f04b86b97447d6/recent-work) · [来源数据](https://github.com/brain-inspired-lab/brain-inspired-lab.github.io/blob/d1fc3b59a948fcd3c33b9af2a3f04b86b97447d6/_data/recent_works.yaml)

| 旧详情 | 论文年份 | 详情中的独立配图 |
| --- | --- | --- |
| [Neuromorphic Computing Paradigms Enhance Robustness through Spiking Neural Networks](https://brain-inspired-lab.github.io/recent-work/neuromorphic-computing-paradigms-enhance-robustness-through-spiking-neural-networks/) | 2025 | 3 张 |
| [CaRe-BN](https://brain-inspired-lab.github.io/recent-work/care-bn-precise-moving-statistics-for-stabilizing-spiking-neural-networks-in-reinforcement-learning/) | 2026 | 3 张 |
| [USP-Gaussian](https://brain-inspired-lab.github.io/recent-work/usp-gaussian-unifying-spike-based-image-reconstruction-pose-correction-and-gaussian-splatting/) | 2025 | 4 张 |

## 教学、招募与联系

| 课程 | 开课时段 | 层次 | 学期 | 课时 |
| --- | --- | --- | --- | --- |
| 数值分析 | 2022 至今 | 本科 | 第二学期 | 48 |
| NeuroAI：从脑科学到脑启发智能 | 2025 至今 | 本科 | 第一学期 | 36 |
| 脑、认知与计算 | 2021–2024 | 研究生 | 第一学期 | 48 |
| 机器学习原理 | 2024 至今 | 研究生 | 第二学期 | 48，其中负责 24 |

四门课均有双语长介绍及一张图，旧页面没有报名表或课件下载。可用原始标题锚点直接定位，例如 `#numerical-analysis`、`#neuroai-from-brain-science-to-brain-inspired-intelligence`、`#brain-cognition-and-computing`、`#principles-of-machine-learning`。[教学](https://brain-inspired-lab.github.io/education/) · [中英课程资料](https://brain-inspired-lab.github.io/assets/lang.json)

博士问答覆盖评估标准、研究兴趣、入学政策、申请时间、研究陈述。个人陈述建议 2–3 页，包括研究兴趣与待解问题、学术背景、已有成果及简短文献综述。博士后申请引导到导师；暑期机会链接学校页面并建议联系老师。页面未给出本年度名额、确切截止日或网页投递表单。历史动态另有明确日期 2025-05-21。[申请](https://brain-inspired-lab.github.io/apply/) · [历史动态](https://brain-inspired-lab.github.io/news/) · [往期新闻链接目标](https://spikecv.github.io/zh/index.html)

联系正文邮箱为 `yuzf12@pku.edu.cn`，页脚维护邮箱为 `hcypkuwork@pku.edu.cn`，两处均为邮件链接。地图短链可打开 Google Maps，但目标地标显示“北京大学逸夫苑”，联系正文写的是理科二号楼 2728 室。联系页两张照片 HTTP 200；两图外层的旧 `a` 元素均无 `href`。[联系页](https://brain-inspired-lab.github.io/contact/) · [旧地图目标](https://maps.app.goo.gl/ahdfwnCyMBeUpZyx9)

招生外链在本次核对中的结果如下。HTTP 状态反映核对时当前网络的响应。

| 旧页面提供的链接 | 核对结果 |
| --- | --- |
| [旧学院招生地址](https://www.ai.pku.edu.cn/zpxx.htm) | HTTP 404。现行学院“研究生招生与培养”栏目列出余肇飞及其研究方向。[学院现行说明](https://www.ai.pku.edu.cn/rcpy1/yjszsypy.htm) |
| [北大研究生招生网](https://admission.pku.edu.cn/index.htm) | HTTP 200 |
| [旧暑期入口](https://admission.pku.edu.cn/xly/index.htm?CSRFT=X8TR-3YTT-QIHJ-EFK3-UF03-GDVI-LA4D-OLNJ) | HTTP 403。学院另有 2026 年夏令营通知，所列 7 月活动在核对日期已结束。[当年通知存档](https://www.ai.pku.edu.cn/info/1088/4090.htm) |

## 旧书签和数据集

首页标题锚点包括 `#research-areas`、`#recent-work`、`#our-publications`、`#our-funders`。团队目录有 `#team`、`#graduated-students`；论文库有 `#publications`；解读列表有 `#recent-work`、`#project-1` 至 `#project-3`；申请页使用 `#doctoral-admissions`、`#postdoctoral-opportunities`、`#summer-camp` 及五个独立问答锚点。成员旧链接存在带及不带 `.html` 的形式。[首页](https://brain-inspired-lab.github.io/) · [团队](https://brain-inspired-lab.github.io/team/) · [申请](https://brain-inspired-lab.github.io/apply/)

下列 10 个数据集详情全部返回 HTTP 200，双语正文配有真实场景、表格或动图。每页正文中可导航的链接为 Projects 面包屑。图文里未见数据下载按钮。这 10 页合计引用 57 个不同的图片及 GIF 地址，全部能够读取。[旧站站点地图](https://brain-inspired-lab.github.io/sitemap.xml)

| 数据集 | 数据集 |
| --- | --- |
| [DENSE-spike and Outdoor-spike](https://brain-inspired-lab.github.io/project/dense-spike-and-outdoor-spike/) | [momVidarReal2021](https://brain-inspired-lab.github.io/project/momvidarreal2021/) |
| [motVidarReal2020](https://brain-inspired-lab.github.io/project/motvidarreal2020/) | [PHM](https://brain-inspired-lab.github.io/project/phm-photo-realistic-high-speed-motion/) |
| [PKU-Spike-Stereo and Spike-KITTI](https://brain-inspired-lab.github.io/project/pku-spike-stereo-and-spike-kitti/) | [PKU-Vidar-DVS](https://brain-inspired-lab.github.io/project/pku-vidar-dvs/) |
| [recVidarReal2019](https://brain-inspired-lab.github.io/project/recvidarreal2019/) | [RSSF](https://brain-inspired-lab.github.io/project/rssf-real-scenes-with-spike-and-flow/) |
| [SPIFT](https://brain-inspired-lab.github.io/project/spift-spikingly-flying-things/) | [SSES](https://brain-inspired-lab.github.io/project/sses-spike-based-synthetic-validation-dataset-for-extreme-scenarios-in-autonomous-driving/) |

成员资料中的若干外链本身有格式问题。Zirui Chen、Yiting Dong、Yi Lu、Changqing Su、Qichao Ma 的 GitHub 链接重复了域名前缀；Jiyuan Zhang 的 Google Scholar 链接没有可见的按钮文字。保留有效图标功能时，可用带名称的链接呈现。[旧 GitHub 链接示例](https://brain-inspired-lab.github.io/members/zirui-chen.html) · [旧 Scholar 链接示例](https://brain-inspired-lab.github.io/members/jiyuan-zhang.html)

何纯宇、陈康和马鹏的个人页都列出 `hcypkuwork@icloud.com` 和同一 GitHub 账号 `hcypkuwork`，无法确定它们分别归属于哪位成员。新版个人页提供实验室联系入口和个人资料存档，网站维护者的 GitHub 仍可从联系页访问。郝泽成的个人页记载了论文总数 20 余篇，其中 17 篇发表于人工智能或机器学习期刊和会议，7 篇为第一或共同第一作者。原文没有给出统计日期，新版介绍研究课题，并从本站论文库列出关联成果。[何纯宇](https://brain-inspired-lab.github.io/members/chunyu-he.html) · [陈康](https://brain-inspired-lab.github.io/members/kang-chen.html) · [马鹏](https://brain-inspired-lab.github.io/members/peng-ma.html) · [郝泽成](https://brain-inspired-lab.github.io/members/zecheng-hao.html)

成员名录逐一核对了旧团队页的 25 位成员和第 26 份独立档案。名录用中英文分别显示单位、身份，以及有记录的年级或毕业信息。较长的研究经历保存在个人页。邮箱、Google Scholar、GitHub 和个人主页使用独立图标。张宝月、丁健豪、徐梓杰和董一廷的学术链接按旧档可追溯的本人主页补全，丁健豪的邮箱采用其个人主页公布的校友邮箱。[固定版本的旧档](https://github.com/brain-inspired-lab/brain-inspired-lab.github.io/tree/d1fc3b59a948fcd3c33b9af2a3f04b86b97447d6/_members) · [张宝月](https://zby715.github.io/) · [丁健豪](https://dingjianhao.github.io/) · [徐梓杰](https://xuzijie32.github.io/Zijie-Xu.github.io/) · [董一廷](https://sunbaby01.github.io/)

## 新版本地验收记录

本机新版使用独立实例，原演示库和操作员编辑记录保留在原处。旧站快照导入 137 条公开记录；重复执行导入不会改写新编辑。导入失败会整体回滚。[本地首页](http://127.0.0.1:8096/) · [内容后台](http://127.0.0.1:8096/admin) · [操作手册](operations.md)

| 核对项 | 新版结果 |
| --- | --- |
| 旧网址和移动阅读 | 47 个原站点地图路径均可达。对包括别名在内的 157 种历史地址做了中英文共 314 次访问，每次至多一次重定向。旧 `/projects/` 仍到近期工作，新建 `/datasets/` 展示 10 项数据集。旧论文查询参数和历史页内书签另有回归检查。[旧地址明细](legacy-urls.md) |
| 成员与成果 | 25 人显示在名册，另保留关联教师黄铁军的个人页。成员和论文之间有 269 处作者关联。三篇研究解读保留原网址、10 张正文配图及原论文入口。[成员](http://127.0.0.1:8096/people) · [近期工作](http://127.0.0.1:8096/recent-work/) |
| 论文查询与配图 | 86 篇论文均有原文或 PDF，可按关键词、年份、会刊及主题组合查询。图片全部实际解码，两处原站图像缺陷采用论文作者在 PLOS 发表的 Fig. 1，卡片、详情和放大图均说明出处及 CC BY 4.0 许可。[论文库](http://127.0.0.1:8096/publications) · [J-52 图源](https://doi.org/10.1371/journal.pcbi.1009640.g001) · [J-34 图源](https://doi.org/10.1371/journal.pcbi.1011019.g001) |
| 教学、申请与联系 | 4 门课程、3 类申请指南、5 个博士申请问答和两类邮箱均可访问。招生入口改用当前可访问的北大页面；原地图地标和办公室地址分开标注。[课程](http://127.0.0.1:8096/education/) · [申请](http://127.0.0.1:8096/join) · [联系](http://127.0.0.1:8096/contact/) |
| 日常维护 | 九类内容可在网页后台维护。验证了中英文草稿预览、发布、撤回、历史版本恢复、数据备份与还原。日常增删改成员、论文和动态不需要操作 Git。[后台操作手册](operations.md) |

**浏览器和媒体验收。** 在运行中的 8096 预览上，Chrome 完成 20 项交互检查，包括两组轮播、触摸切换、主题记忆、搜索及翻页、切换语言后返回详情、放大论文图，以及键盘展开或收起数据集动图。120 次布局检查均没有横向溢出，其中 94 次覆盖全部 47 个旧页面的中英文手机视图。10 个数据集的全部 57 张图可在正文查看；大型 GIF 在访客展开后加载。浏览器实际解码的 192 个不同图像中，190 个已从固定版本恢复到本机，另 2 个来自 PLOS。镜像与数据库可独立恢复。[镜像准备与离线核验](legacy-media.md)

**按出版方核对的书目信息。** SpikeDiff 的会刊为 ICCV 2025，第 7905–7914 页。SNN-RAT 按 NeurIPS 的最终版本补全题名结尾的 “Training”，并核对署名顺序。NMDA 论文按 PLOS 记录核对为 2023 年第 19 卷第 4 期，文章编号 e1011019。[CVF 论文页](https://openaccess.thecvf.com/content/ICCV2025/html/Yang_SpikeDiff_Zero-shot_High-Quality_Video_Reconstruction_from_Chromatic_Spike_Camera_and_ICCV_2025_paper.html) · [NeurIPS 论文页](https://proceedings.neurips.cc/paper_files/paper/2022/hash/9cf904c86cc5f9ac95646c07d2cfa241-Abstract-Conference.html) · [PLOS 引用记录](https://doi.org/10.1371/journal.pcbi.1011019)

**资料适用范围。** 名册、课程年份、早期新闻和申请经验反映旧站公开快照。实际招生名额、期限以当期官方通知为准。三个百度网盘数据链接已核对到提取码页面，数据包内容未下载核验。中文版设为首次访问默认语言，访客选择英语后跨页保留。

**开发回归。** 本次整站 59 项自动化测试通过。涉及旧数据时，另有用例验证中断后回滚、重导入保留人工修改，以及两个初始化进程并发运行时保持演示资料与旧站资料隔离。[导入回归测试](../tests/test_legacy_import.py) · [运行命令](../README.md)
