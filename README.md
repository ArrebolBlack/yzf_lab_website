# 实验室主页

这是北京大学脑启发实验室双语网站的本机预览。主导航提供首页、论文、成员、新闻、相册和加入我们六个入口。首页以图文介绍三个研究方向。下方“代表成果”展示精选论文，可点“全部论文”进入论文库。来访者可从页脚的简写地址进入联系页，查看完整地址、地图和到访照片。操作员在浏览器中编辑、预览和发布九类内容，日常维护无需重建。[中文首页](http://127.0.0.1:8096/?lang=zh) · [English](http://127.0.0.1:8096/?lang=en) · [旧站功能对照](docs/legacy-parity.md)

中英文页头和浏览器图标使用 NAI「游鱼与飞鸟」。两套标识均保存了矢量原稿、透明 PNG 与深色背景用的反白版。[游鱼与飞鸟素材包](design/nai/fish-flight/NAI-fish-flight.zip) · [脑与芯片圆徽素材包](design/nai/brain-chip/NAI-logo-kit.zip) · [设计说明](docs/design-references.md)

## 余肇飞个人主页

余老师的个人主页默认采用邓志杰版，与实验室网站在同一仓库维护。启动实验室网站即可从成员名录、余老师的档案和申请入口进入同语言的个人主页。以下命令也可单独构建个人站，在 8098 端口预览。[中文主页](http://127.0.0.1:8096/zhaofei-yu/) · [English](http://127.0.0.1:8096/zhaofei-yu/en/) · [备用朱军版](http://127.0.0.1:8096/zhaofei-yu/zhu/) · [维护说明](personal-site/README.md)

```powershell
.\.venv\Scripts\python.exe -m pip install -r personal-site/requirements.txt
.\.venv\Scripts\python.exe personal-site/build.py
.\.venv\Scripts\python.exe -m http.server 8098 --bind 127.0.0.1 --directory personal-site/dist
```

## 在另一台设备继续开发

实验室网站在 `main` 上继续开发。新设备从 `main` 获取页面、样式和首页录像，再从 [migration-v4](https://github.com/ArrebolBlack/yzf_lab_website/releases/tag/migration-v4) 下载内容库与旧站素材。SQLite 快照保存 137 条公开内容、364 个编辑版本和 137 条稳定地址映射，包含三个研究方向最新发布的中英文简介。素材包包含 190 个图片文件及 1 份许可证。

**1. 克隆主线。** 在新设备安装 Git、GitHub CLI 和 Python 3.12，用有仓库权限的账号执行 `gh auth login`。在准备存放项目的目录打开 PowerShell。以下命令会检出并跟踪远端 `main`。后两步在同一个窗口执行。

```powershell
$ErrorActionPreference = 'Stop'
gh repo clone ArrebolBlack/yzf_lab_website -- --branch main --single-branch
if ($LASTEXITCODE -ne 0) { throw '克隆失败，请检查 GitHub 登录状态和当前目录。' }
Set-Location -LiteralPath yzf_lab_website

if (Get-Command py -ErrorAction SilentlyContinue) {
    py -3.12 -m venv .venv
} else {
    python -m venv .venv
}
if ($LASTEXITCODE -ne 0) { throw '创建虚拟环境失败。' }
$pythonExe = (Resolve-Path '.\.venv\Scripts\python.exe').Path
& $pythonExe -c "import sys; sys.exit(sys.version_info[:2] != (3, 12))"
if ($LASTEXITCODE -ne 0) { throw '此项目需要 Python 3.12。' }
& $pythonExe -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw '安装依赖失败。' }
```

**2. 恢复内容、编辑历史和素材。** 请使用空的实例目录。如果设备已有本站实例，可将下面的 `instance\brain-inspired` 换成新的目录名，保留原有编辑记录。脚本先核验迁移包的 SHA-256 清单，再核验清单中的两个附件。

```powershell
$release = 'migration-v4'
$env:YZF_INSTANCE_DIR = Join-Path $PWD 'instance\brain-inspired'
$bundle = Join-Path $PWD "instance\$release"
if ((Test-Path -LiteralPath $env:YZF_INSTANCE_DIR) -and
    (Get-ChildItem -LiteralPath $env:YZF_INSTANCE_DIR -Force | Select-Object -First 1)) {
    throw '目标实例已有文件，请另选空目录。'
}
gh release download $release --repo ArrebolBlack/yzf_lab_website --dir $bundle
if ($LASTEXITCODE -ne 0) { throw '迁移附件下载失败。' }

$manifest = Join-Path $bundle 'SHA256SUMS.txt'
if ((Get-FileHash -LiteralPath $manifest -Algorithm SHA256).Hash -ne
    'C3A2ADE27354544709D9767917AB5902D4A7AF7A872BB5313BC485F6AA64E6C9') {
    throw 'SHA256SUMS.txt 与本次交接登记的校验值不符。'
}
foreach ($line in Get-Content -LiteralPath $manifest) {
    $expected, $filename = $line.Trim() -split '\s+', 2
    $file = Join-Path $bundle $filename
    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $expected) {
        throw "迁移附件校验失败：$filename"
    }
}
& $pythonExe manage.py restore (Join-Path $bundle 'content-history.sqlite3') (Join-Path $env:YZF_INSTANCE_DIR 'lab.sqlite3')
if ($LASTEXITCODE -ne 0) { throw '数据库恢复失败。' }
Expand-Archive -LiteralPath (Join-Path $bundle 'legacy-media.zip') -DestinationPath $env:YZF_INSTANCE_DIR
& $pythonExe manage.py init
if ($LASTEXITCODE -ne 0) { throw '初始化操作员失败。' }
& $pythonExe scripts/prepare_legacy_media.py --verify
if ($LASTEXITCODE -ne 0) { throw '旧站素材核验失败。' }
```

**3. 验证并启动。** 本次交接的验收基线为 95 项测试通过、191 个素材文件通过校验。在同一个窗口执行以下命令，然后打开[中文首页](http://127.0.0.1:8096/?lang=zh)、[英文首页](http://127.0.0.1:8096/?lang=en)或[内容后台](http://127.0.0.1:8096/admin)。后台操作员和会话密钥在新设备上生成，首次登录资料位于实例目录的 `preview-account.txt`。

```powershell
& $pythonExe -m unittest discover -s tests
if ($LASTEXITCODE -ne 0) { throw '回归测试失败。' }
& $pythonExe manage.py run --port 8096
```

恢复后，打开中英文首页核对以下三处。

- 校园首图展示北大西门照片，右下角只显示画面。实验室名称下方的主旨为“理解生物视觉，启发机器智能”，英文为“Understanding Biological Vision to Advance Machine Intelligence”。
- “研究方向”的三个简介分别说明如何从视网膜放电还原画面、让脉冲网络从无标注视频学习，以及通过多视角脉冲记录重建三维场景。英文对应段落分别提到 “recorded spikes”、“unlabelled video” 和 “3D structure”。往下到“代表成果”可以打开论文。
- 页脚左栏依次显示“北京大学”“人工智能研究院”“理科二号楼 2728 室”。英文短地址为“Room 2728, Science Building 2”。点短地址进入联系页，查看完整地址和地图。

以后在干净的 `main` 工作区执行 `git pull --ff-only origin main` 即可获取模板和样式更新。首页简介由当前实例的内容库提供。已有旧版实例时，可按第 2 步将本次快照恢复到新的空目录，再用该目录启动。如果要沿用本机后续编辑，可在原实例后台的“研究方向”中按[双语简介](content/legacy/research.json)更新三个条目并发布。

以后重新启动，只需在项目根目录设置同一个 `YZF_INSTANCE_DIR`，再运行 `.\.venv\Scripts\python.exe manage.py run --port 8096`。本机后续的后台编辑保存在该实例中，下次交接前请按[备份与还原说明](docs/operations.md)保存最新数据。下面的 `init --legacy` 仅用于从旧站公开资料建库，恢复此版本请使用上面的迁移附件。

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
.\.venv\Scripts\python.exe scripts/prepare_legacy_media.py --verify
```

## 常用后台操作

- 在“站点设置 → 实验室信息 → 首页首屏图”选择“北京大学 · 西门”（`pku-campus.webp`）。团队合照单独维护，来访照片及其地点名称在“招募与联系 → 联系页图片”维护。保存站点草稿后，可分别打开“中文相册预览”和“English gallery preview”。发布后打开相册，核对照片与所选数据集的录像。[公开相册](http://127.0.0.1:8096/gallery/)
- 在论文的会刊全称末尾填写经核实的报告或奖项括注，如 `(Oral)`。在资源栏填写论文实际提供的网址，发布后核对项目网站、代码、数据或 Hugging Face 等入口的图标、文字和目的页。[论文目录](http://127.0.0.1:8096/publications)
- 在成员的“成员名录简介”填写简短的所属机构、身份或已确认去向。邮箱、Google Scholar、GitHub 和个人主页各有对应图标，按本人已有公开渠道填写。[成员名录](http://127.0.0.1:8096/people)
- 在“加入与联系”维护申请指南。加入页将博士、博士后、暑期科研分别链接到独立说明。发布后从相应入口打开，核对材料、时限与申请邮箱。[加入我们](http://127.0.0.1:8096/join)
- 在站点设置中填写可选的中英文“页脚短地址”，在“招募与联系”维护完整地址、地图和邮箱。页脚的简写地址和联系入口均通往联系页。更多字段及内容发布步骤见手册。[来访信息](http://127.0.0.1:8096/contact/) · [操作与交接手册](docs/operations.md)

## 交接与设计资料

| 想完成的工作 | 文档 |
| --- | --- |
| 核对旧网址、图片与申请外链、交互行为及新版实测差异 | [旧站功能对照与验收记录](docs/legacy-parity.md) · [旧网址映射](docs/legacy-urls.md) |
| 在后台维护内容、找回账号、备份和恢复 | [操作与交接手册](docs/operations.md) |
| 定位代码和运行数据，评估迁移与正式托管 | [实现架构](docs/architecture.md) |
| 查阅产品边界、页面行为和验收用例 | [需求与设计](docs/requirements-and-design.md) |
| 核对校园首图、各栏目的指定参照和图片来源 | [当前设计参考与素材来源](docs/design-references.md) |
| 查阅早期同行调研 | [设计参考目录](docs/reference-catalog.md) · [参考站逐站目录](docs/reference-sites.md) · [首页调研报告](docs/lab-homepage-benchmark.md) |
| 查看首页盲评、科研文案依据与本轮取舍 | [首页评审与实测](docs/editorial-review.md) |
| 继续在本仓库开发 | [项目协作说明](AGENTS.md) |
