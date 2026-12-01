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
