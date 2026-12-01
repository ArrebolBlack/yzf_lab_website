# 实验室主页

这是北京大学脑启发实验室网站的本机预览。访客可以切换中英文，查成员与论文、读研究解读、看课程与数据集，并从申请指南或联系页找到导师和学校渠道。操作员可以在浏览器中编辑、预览和发布九类内容，并恢复历史版本。本次修订以实验室旧站的公开资料和可操作功能为基线。[旧站功能对照与验收记录](docs/legacy-parity.md)

## 余肇飞个人主页

余老师的中英文个人主页与实验室网站在同一仓库维护。简介、代表论文、Teaching 和履历位于 [personal-site](personal-site/README.md)。在仓库根目录使用下面的命令构建和预览个人站。[中文主页](http://127.0.0.1:8098/) · [English](http://127.0.0.1:8098/en/) · [Teaching](http://127.0.0.1:8098/en/teaching/)

```powershell
.\.venv\Scripts\python.exe -m pip install -r personal-site/requirements.txt
.\.venv\Scripts\python.exe personal-site/build.py
.\.venv\Scripts\python.exe -m http.server 8098 --bind 127.0.0.1 --directory personal-site/dist
```

## 在另一台设备继续开发

用有权访问私有仓库的 GitHub 账号登录 GitHub CLI。在 Windows 上安装 Python 3.12，然后在 PowerShell 执行以下命令。迁移快照包含这次交接时的 137 条内容、317 个编辑版本及旧站原图。

```powershell
gh repo clone ArrebolBlack/yzf_lab_website
cd yzf_lab_website
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:YZF_INSTANCE_DIR = Join-Path $PWD 'instance\brain-inspired'
$bundle = Join-Path $PWD 'instance\migration-v1'
gh release download migration-v1 --dir $bundle
.\.venv\Scripts\python.exe manage.py restore (Join-Path $bundle 'content-history.sqlite3') (Join-Path $env:YZF_INSTANCE_DIR 'lab.sqlite3')
Expand-Archive -LiteralPath (Join-Path $bundle 'legacy-media.zip') -DestinationPath $env:YZF_INSTANCE_DIR
.\.venv\Scripts\python.exe manage.py init
.\.venv\Scripts\python.exe manage.py run --port 8096
```

打开[访客首页](http://127.0.0.1:8096/)或[内容后台](http://127.0.0.1:8096/admin)。新设备的操作员密码由初始化命令生成，保存在 `instance/brain-inspired/preview-account.txt`。迁移附件和 SHA-256 校验值也可从[首次开发交接](https://github.com/ArrebolBlack/yzf_lab_website/releases/tag/migration-v1)下载。后续通过后台发布的修改保存在设备的 SQLite 实例中，下一次交接前请按[备份与还原说明](docs/operations.md)备份当时的实例。

## 从旧站公开资料初始化

在项目根目录打开 PowerShell。首次安装需要 Python 3.12，并能从配置的软件源安装依赖。`python --version` 应显示 `Python 3.12.x`。在新检出的项目中执行以下命令。已有本项目虚拟环境时，可以从安装依赖那一步继续。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:YZF_INSTANCE_DIR = (Join-Path $PWD 'instance\brain-inspired')
.\.venv\Scripts\python.exe manage.py init --legacy
.\.venv\Scripts\python.exe manage.py run --port 8096
```

新版预览使用端口 `8096`，前一轮演示使用 `8095`。保留运行服务的窗口，在同一台电脑打开[新版访客首页](http://127.0.0.1:8096/)或[新版内容后台](http://127.0.0.1:8096/admin)。首次初始化会在所选实例创建 `operator` 账号，随机密码保存在 `instance/brain-inspired/preview-account.txt`。按 `Ctrl+C` 停止服务。在新的 PowerShell 窗口重新启动时，先执行上面的实例目录设置，再执行最后一条启动命令。

`init --legacy` 只向内容为空的实例导入旧站资料。已完成导入的实例再次执行时会跳过，保留操作员的编辑。如果实例已有其他内容，程序会提示另选目录。选择另一实例后，可沿用 `manage.py init --demo` 载入示例，或运行 `manage.py init` 自行录入。旧站图片可从固定版本恢复到实例目录，前台优先读取本机副本。申请由导师或校方渠道受理。[旧站图片准备与核验](docs/legacy-media.md) · [实例切换、账号交接、备份与还原](docs/operations.md)

研究解读页与全站页脚都能进入[数据集目录](http://127.0.0.1:8096/datasets/)。旧书签 `/projects`、`/projects/` 及 `/projects/index.html` 继续直达[研究解读](http://127.0.0.1:8096/recent-work/)。

## 开发与验证

本地栈使用 Python 3.12、Flask 3.1、Jinja 模板、SQLite 和 Waitress。页面从数据库读取最新公开版本，日常更新无需构建。[应用](src/labsite/) · [模板](src/labsite/templates/) · [静态资源](public/) · [旧站导入资料](content/legacy/) · [演示资料](content/demo.json) · [依赖版本](requirements.txt)

从项目根目录运行已有测试。在已激活的项目虚拟环境中，同一命令可写为 `python -m unittest discover -s tests`。

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

## 交接与设计资料

| 想完成的工作 | 文档 |
| --- | --- |
| 核对旧网址、图片与申请外链、交互行为及新版实测差异 | [旧站功能对照与验收记录](docs/legacy-parity.md) · [旧网址映射](docs/legacy-urls.md) |
| 在后台维护内容、找回账号、备份和恢复 | [操作与交接手册](docs/operations.md) |
| 定位代码和运行数据，评估迁移与正式托管 | [实现架构](docs/architecture.md) |
| 查阅产品边界、页面行为和验收用例 | [需求与设计](docs/requirements-and-design.md) |
| 为首页视觉、栏目和内页选择参照 | [当前采用的 12 个设计参考](docs/design-references.md) |
| 查阅早期同行调研 | [设计参考目录](docs/reference-catalog.md) · [参考站逐站目录](docs/reference-sites.md) · [首页调研报告](docs/lab-homepage-benchmark.md) |
| 查看首页盲评、科研文案依据与本轮取舍 | [首页评审与实测](docs/editorial-review.md) |
| 继续在本仓库开发 | [项目协作说明](AGENTS.md) |
