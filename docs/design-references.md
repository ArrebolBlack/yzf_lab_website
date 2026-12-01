# 实验室网站设计参考

2026 年 12 月 1 日更新。首页的画面和阅读节奏以 MIT CSAIL、Berkeley BAIR 为主要参考。栏目与内容关系参考四个国内实验室，其余六站分别用于解决某一页的具体问题。此前的逐站评分保存在[调研记录](lab-homepage-benchmark.md)。

## 首屏的画面与阅读节奏

| 参考 | 看哪一处 | 本站的取舍 |
| --- | --- | --- |
| MIT CSAIL | 建筑全景占据桌面首屏的大部分空间。研究主题落在场景上，访客可以直接打开对应的研究报道。[首页](https://www.csail.mit.edu/) | 用一段真实观测介绍神经形态视觉。访客先看重建画面，点播放可观察车辆驶过，也可展开三个时刻的画面逐帧比较。 |
| Berkeley BAIR | 首屏的校园影像很宽，标题和说明在各自的底色上清晰可读。往下滚动，人物与研究图文有疏有密，手机上也有明确的先后顺序。[首页](https://bair.berkeley.edu/) | 首段以研究简介和车辆重建画面介绍工作对象。接下来三个方向分别有一项代表作。WISA 有实验对照图，H-MT 和 SNNTracker 用短文交代贡献。 |

首页录像取自 recVidarReal2019 的重建演示。固定脉冲相机记录一辆车以约 100 公里/小时驶过。“采样帧与数据集”可展开动画的第 34、67、134 帧。SNNTracker 在另一项工作中研究如何从脉冲流跟踪多个目标。WISA 使用视网膜神经元的放电重建视频，成果图比较论文表 1 中的两种解码条件。器件外观可在研究方向栏目查看。[汽车演示原图](https://brain-inspired-lab.github.io/images/dataset_image/car-100kmh.gif) · [原始数据与使用条件](https://www.pkuml.org/resources/pku-spike-high-speed.html) · [SNNTracker 摘要](https://pubmed.ncbi.nlm.nih.gov/40956689/) · [WISA 原论文第 5 页](https://eprints.whiterose.ac.uk/id/eprint/229505/1/1-s2.0-S0893608025007439-main.pdf#page=5)

### 配色与识别

实测参考网页的样式，CSAIL 使用黑色 `#000000` 和深灰 `#222222`，BAIR 使用深蓝 `#002676` 和浅灰 `#F3F3F3`。北大 HMI 的强调色为酒红 `#8F1D2B`，清华 NLP 使用紫色 `#7C3AED`。[CSAIL](https://www.csail.mit.edu/) · [BAIR](https://bair.berkeley.edu/) · [北大 HMI](https://pkuhmi.com/) · [清华 NLP](https://nlp.csai.tsinghua.edu.cn/)

本站采用群青 `#273EA5`、近黑 `#191B22`、白色和中性灰。桌面首页左侧展示车辆重建录像，右侧介绍研究。手机先显示研究简介，再显示录像。浅色主题用白底蓝标题。页首标志的圆心和分段弧线呼应实验室的视觉研究。WISA 结果图用不同点形区分两种解码条件，读者在灰度画面中也能对照数值。

## 栏目如何衔接

| 参考 | 访客可以怎样走 | 对本站的意义 |
| --- | --- | --- |
| 清华 NLP | 首页的 MiniCPM-V 项目通往代码库和相应的招募条目，成员名录按身份分组，可查单位与研究兴趣。[首页](https://nlp.csai.tsinghua.edu.cn/) · [成员名录](https://nlp.csai.tsinghua.edu.cn/staff) | 本站成员目录可按身份跳读。读者能在负责人条目找到研究方向与公开联系方式，也能从方向页的论文署名进入成员档案。 |
| 北大 CoRe | 从 Analogy 主题能连续读到不同年份的同题论文，再按单篇记录进入作者、代码、数据或补充材料。[首页](https://pku.ai/) · [Analogy 主题页](https://pku.ai/tag/analogy/) | 首页为每个方向选一篇起点。方向详情承接其余相关论文，题名、署名和资源来自同一篇论文记录。 |
| 上海交大 APEX | 研究项目和数据集各有目录，访客可从导航直接寻找要使用的材料。[首页](https://apex.sjtu.edu.cn/) · [项目目录](https://apex.sjtu.edu.cn/projects) | 看到实验样例后，读者可在“研究数据”找到对应项目记录，也可进入完整数据集目录。 |
| 北大 HMI | 首页将研究与申请分别设为入口。申请页在邮箱附近列出简历、研究兴趣、项目链接及与课题组的契合点。[首页](https://pkuhmi.com/) · [申请页](https://pkuhmi.com/join-us) | 研究简介末尾链接成果，主导航和团队栏目通往申请指南。具体材料、收件人和渠道由实验室在申请页维护。 |

## 各内页的局部参考

| 参考范围 | 值得沿用的编辑方法 |
| --- | --- |
| 武汉大学 GPCV · 申请 | 研究生申请说明把邮箱、简历与成绩单放在一起，博士后另列程序。本站按申请对象组织，由操作员维护各自需要的材料。[课题组首页](https://gpcv.whu.edu.cn/index.html) · [加入页](https://gpcv.whu.edu.cn/contact.html) |
| 北大 LIKE · 研究方向 | 中文首页三个方向各有“了解相关研究”入口。用本站的方向字段关联论文，可以让读者看完方向说明，继续浏览同一主题的工作。[中文首页](https://likelabpku.github.io/zh/index.html) |
| 浙大 REAL · 项目资源 | HuggingGPT 条目提供论文、代码与演示，其他项目按实际材料给链接。本站论文和数据集也只展示该条目实际公开的资源。[中文首页](https://zjureal.com/zh/index.html) · [项目页](https://zjureal.com/zh/projects.html) |
| 交大 DENG · 团队照片与论文短文 | 会议桌旁的合影写明地点与年份，LatentUM 用一句话写清图文交错推理这一贡献。本站将活动名称与日期写进团队照片自己的图注，并为代表作各写一句可核查的贡献。[首页](https://sjtu-deng-lab.github.io/) |
| 杨耀东 · 个人档案 | 个人介绍附近提供 Google Scholar、DBLP 和联系方式。本站成员页也把已公开的学术主页、联系渠道和论文入口放在姓名附近。[个人主页](https://yangyaodong.com/) |
| 复旦 FVL · 仅论文页 | 按年份浏览题名、原序作者和会刊，读者无需逐篇打开。本站论文库以这些信息作为列表的阅读顺序，并保留主题与关键词组合查找。[论文页](https://fvl.fudan.edu.cn/publications.html) |

## 换材料时怎么复核

打开桌面和手机首页，请一位初访者说出图里的对象，从感兴趣的方向选一篇论文，并指出它解决了什么问题。想查证实验的访客应能从图走到原论文，想复用数据的访客应能找到发布方和使用条件。申请者则应能从首页找到适用于自己的指南。后台更换首图、结果图和首页数据集的步骤见[操作手册](operations.md)。
