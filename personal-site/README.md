# 余肇飞个人主页

本目录是[实验室网站仓库](../README.md)中的余肇飞个人站。主站采用邓志杰版，提供中英文首页、论文、课程和个人履历。朱军版保留在 `/zhu/`，共用同一份人物资料、论文、课程和图片。备用版页脚可返回主站当前语言的同一栏目，并保留论文、课程或章节书签。

## 构建与预览

在实验室仓库根目录用 PowerShell 执行。首次检出时可用 `python -m venv .venv` 创建 Python 3.12 环境。

| 设计 | 中文预览 | 英文预览 |
| --- | --- | --- |
| 主站 · 按研究方向浏览论文 | [中文首页](http://127.0.0.1:8098/) | [English](http://127.0.0.1:8098/en/) |
| 备用版 · 侧栏导航，首页展示研究动态 | [中文首页](http://127.0.0.1:8098/zhu/) | [English](http://127.0.0.1:8098/zhu/en/) |

```powershell
.\.venv\Scripts\python.exe -m pip install -r personal-site/requirements.txt
.\.venv\Scripts\python.exe personal-site/build.py
.\.venv\Scripts\python.exe -m http.server 8098 --bind 127.0.0.1 --directory personal-site/dist
```

原 `/deng/` 下的中英文首页、论文、教学与履历书签会转到主站对应地址，查询参数和页内锚点随跳转保留；禁用 JavaScript 时仍可在原地址直接阅读。可用[旧版英文课程书签](http://127.0.0.1:8098/deng/en/teaching/?from=bookmark#principles-of-machine-learning)对照[当前课程页](http://127.0.0.1:8098/en/teaching/?from=bookmark#principles-of-machine-learning)。

实验室 Flask 应用将个人站挂在 `/zhaofei-yu/`。从[中文主页](http://127.0.0.1:8096/zhaofei-yu/)或[英文主页](http://127.0.0.1:8096/zhaofei-yu/en/)点实验室或申请指南，即可返回同语言的实验室首页或加入页。Flask 从 [build.py](build.py) 的 `render_pages(mounted=True)` 直接取得页面，图片和样式取自 `public/`。站内链接与资源均使用相对路径，支持给整个 Flask 应用添加部署前缀。

独立部署时将 `personal-site/dist/` 整个目录作为静态站点发布。命令行默认写入该目录，也可调用 `build(output=目标目录)`。此模式沿用人物资料中登记的公开实验室与申请网址。

## 内容维护

个人资料、论文和课程分别在 [profile.json](content/profile.json)、[papers.json](content/papers.json)、[courses.json](content/courses.json) 中维护。当前资料来自北大师资页、论文出版记录与实验室公开课程档案。每项课程和论文使用独立的 `slug`，修改标题时保留这个值，以便中英文书签继续定位原条目。页面布局在 [src/templates](src/templates/)，样式、脚本和肖像在 [public](public/)。替换个人肖像时更新 `public/portrait.jpg`，并在这里登记出处。[北京大学人工智能研究院](https://www.ai.pku.edu.cn/info/1481/4000.htm) · [原课程资料](https://brain-inspired-lab.github.io/education/) · [肖像来源](https://brain-inspired-lab.github.io/images/team/zhaofei-yu.jpeg)

编辑内容、模板或样式后，重新执行构建命令并刷新预览。打开[机器学习原理](http://127.0.0.1:8098/teaching/#principles-of-machine-learning)，切换到英文，核对 48 学时中负责 24 学时的说明。再从首页打开一篇代表论文，检查作者顺序、题名与原文链接。

## 主站 · 邓志杰版

首页的「个人简介」等主要栏目和各内页的主标题下方采用 1 像素灰线，页脚上方的线稍浅。姓名、研究方向、论文年份和单门课程靠字号与留白区分层次。首页姓名下方可直接进入论文、教学和履历。教学页按培养层次分组，每门课的标题保留原有书签，授课时间与学时列在标题下。

姓名、院系、栏目、论文题名和课程名采用近黑色 `#191B22`。题名下的细线提示可以打开原文，作者列表用深灰衬出加粗的余老师署名。会刊、年份、代码链接和普通导航也用深灰 `#595C62`。邮箱、申请指南、栏目旁的“更多”和“详情”、内页当前导航使用实验室红 `#B32630`。鼠标悬停或键盘聚焦时，链接变红并显示下划线。[实验室配色说明](../docs/design-references.md#首页配色)

首页左侧放姓名、职务、单位、邮箱与学术链接，右侧为肖像。简介后依次是申请指南、代表论文、荣誉、学术服务和教学。论文首页按研究方向排列，点“更多”可打开带研究简介、配图和来源的年份目录。[邓志杰个人主页](https://thudzj.github.io/) · [余肇飞英文师资档案](https://www.ai.pku.edu.cn/en/info/1403/2269.htm) · [中文师资档案](https://www.ai.pku.edu.cn/info/1481/4000.htm) · [实验室申请指南](https://brain-inspired-lab.github.io/apply/)

页面使用 [deng 模板](src/templates/deng/) 和 [deng.css](public/deng.css)。论文的 `topic` 决定首页分组，题名、署名、会刊和年份与论文内页读取同一条记录。更改后可打开[英文 WISA 条目](http://127.0.0.1:8098/en/publications/#wisa)，核对切换中文后仍定位在这篇论文。

## 备用站 · 朱军版

页面按清华大学朱军老师的个人主页改版。桌面使用居中的双栏白底布局，左栏为人物照、姓名、职务和导航，右栏为院系横幅与正文。首页用橙色小标题区分简介、研究动态、教学和联系，蓝色文字链接可直接打开论文、课程和邮箱。小屏将人物信息和目录移到正文上方。[参考首页](https://ml.cs.tsinghua.edu.cn/~jun/index.shtml) · [参考教学页](https://ml.cs.tsinghua.edu.cn/~jun/teaching.shtml) · [参考论文页](https://ml.cs.tsinghua.edu.cn/~jun/publications.shtml)

- 横幅左侧使用北京大学人工智能研究院的联合标识，右侧使用 Bcnof 拍摄的北大西门照片。照片在页面中裁切为横幅，页脚保留摄影者、原图和许可。两幅图随个人站构建，可离线显示。[研究院标识](https://www.ai.pku.edu.cn/style/lgoo8.png) · [西门照片](https://commons.wikimedia.org/wiki/File:PekingUniversityGate.JPG) · [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)
- 首页“研究动态”读取最近一个发表年份的论文和设有 `highlight` 的代表作，按发表年份排列。用 `method_name` 指定正文中可点击的方法名，论文书签沿用原有 `slug`。展开“背景图像”可看 Susanne E. Hausselt 的兔视网膜细胞双光子显微图，署名、来源与许可在 `profile.json` 的 `micrograph` 中维护。[PLOS Biology 原图](https://journals.plos.org/plosbiology/article?id=10.1371/image.pbio.v05.i07) · [图像许可](https://commons.wikimedia.org/wiki/File:A_directional_starburst_amacrine_cell.png)
- 论文按年显示作者、原题和会刊，展开条目可读研究简介。有 `highlight` 的条目还提供配图、双语图注、署名及许可。WISA 展示原始视频帧和解码重建，SpikingJelly 展示手势事件和按时间累积的结果。[WISA 图 2](https://eprints.whiterose.ac.uk/id/eprint/229505/1/1-s2.0-S0893608025007439-main.pdf#page=3) · [SpikingJelly 图 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10558124/#F3)
