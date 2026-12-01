# 余肇飞个人主页

本目录是[实验室网站仓库](../README.md)中的个人站。中文和英文各有首页、代表论文、教学课程和个人履历四页。源码、双语内容与头像随仓库交接，构建后的 `personal-site/dist/` 可直接用于静态托管。

## 构建与预览

在实验室仓库根目录用 PowerShell 执行。首次检出时可用 `python -m venv .venv` 创建 Python 3.12 环境。启动后打开[中文预览](http://127.0.0.1:8098/)或[英文预览](http://127.0.0.1:8098/en/)。

```powershell
.\.venv\Scripts\python.exe -m pip install -r personal-site/requirements.txt
.\.venv\Scripts\python.exe personal-site/build.py
.\.venv\Scripts\python.exe -m http.server 8098 --bind 127.0.0.1 --directory personal-site/dist
```

## 内容维护

个人资料、论文和课程分别在 [profile.json](content/profile.json)、[papers.json](content/papers.json)、[courses.json](content/courses.json) 中维护。当前资料来自北大师资页、论文出版记录与实验室公开课程档案。每项课程和论文使用独立的 `slug`，修改标题时保留这个值，以便中英文书签继续定位原条目。页面布局在 [src/templates](src/templates/)，样式、脚本和肖像在 [public](public/)。替换个人肖像时更新 `public/portrait.jpg`，并在这里登记出处。[北京大学人工智能研究院](https://www.ai.pku.edu.cn/info/1481/4000.htm) · [原课程资料](https://brain-inspired-lab.github.io/education/) · [肖像来源](https://brain-inspired-lab.github.io/images/team/zhaofei-yu.jpeg)

编辑内容、模板或样式后，重新执行构建命令并刷新预览。打开[机器学习原理](http://127.0.0.1:8098/teaching/#principles-of-machine-learning)，切换到英文，核对 48 学时中负责 24 学时的说明。再从首页打开一篇代表论文，检查作者顺序、题名与原文链接。

## 首页选材与配图

同行可以从首页的研究问题找到对应论文。参考杨耀东个人主页按问题引出具体工作的做法，首页先给出可读的短题名、会刊与结果图，论文详情保留完整书目信息。选课学生则能直接看到课程层次、学期与授课年份，点课名即到对应条目。这借鉴了 Jitendra Malik 将授课时间与课程链接并列的方式。[杨耀东个人主页](https://yangyaodong.com/) · [Jitendra Malik 个人主页](https://people.eecs.berkeley.edu/~malik/)

- 首屏使用 Susanne E. Hausselt 拍摄的兔视网膜细胞显微图介绍研究对象。图注标明双光子成像，页面按视口显示局部，点击可查看完整图像。更换首图时一并更新 `profile.json` 的 `micrograph`、替代文字、来源、署名和许可。[PLOS Biology 原图](https://journals.plos.org/plosbiology/article?id=10.1371/image.pbio.v05.i07) · [所用图像及许可](https://commons.wikimedia.org/wiki/File:A_directional_starburst_amacrine_cell.png)
- 论文的可选 `highlight` 字段控制首页图文。WISA 使用图 2A 的样例展示原始刺激与神经解码重建的对应关系，SpikingJelly 使用图 3F–G 展示事件相机记录的手势和分窗累积结果。两种语言共用图片，各自维护短题名、贡献和读图说明。原图出处与许可随每幅图展示。[WISA 图 2](https://eprints.whiterose.ac.uk/id/eprint/229505/1/1-s2.0-S0893608025007439-main.pdf#page=3) · [SpikingJelly 图 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10558124/#F3)
- 最近一个发表年份的其余论文可在首页显示最多三篇，按论文的 `slug` 进入详情。可用 `short_title` 与 `venue_short` 设置双语短题名和会刊简称。
