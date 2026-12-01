# 旧站书签与迁移地址

2026 年 12 月 1 日按原站站点地图、已发布的重定向表及 Jekyll 源文件核对。原地图列出 47 页，包括首页、7 个栏目、26 个成员档案、3 篇近期研究和 10 个数据项目。地图中仍使用旧配置域名 `hcypkumain.github.io`。核验时使用这些路径访问实验室公开站点。[原站地图](https://brain-inspired-lab.github.io/sitemap.xml) · [原站重定向表](https://brain-inspired-lab.github.io/redirects.json) · [核对的源版本](https://github.com/brain-inspired-lab/brain-inspired-lab.github.io/tree/d1fc3b59a948fcd3c33b9af2a3f04b86b97447d6)

| 旧地址 | 新地址 | 使用方式 |
| --- | --- | --- |
| `/`、`/index.html`、`/home/` | `/` | 首页 |
| `/team/`、`/author`、`/people` | `/people` | 成员目录 |
| `/members/{原成员标识}`、`/members/{原成员标识}.html` | `/people/{原成员标识}` | 同一人的公开档案 |
| `/papers/`、`/publications`、`/research_highlights`、`/publication_types/`、`/publication-type/{1–6}/` | `/publications` | 原站这六个类别入口均打开完整论文库 |
| `/research.html` | `/publications` | 保留这份历史文件指向的论文库 |
| `/research`、`/research/` | `/#research-areas` | 方向已并入首页。带原方向标识的书签直接定位对应的方向，例如 `/research?lang=en#spiking-networks` 到达 `/?lang=en#area-spiking-networks` |
| `/recent-work/` 及 3 篇 `/recent-work/{标识}/` | 原路径 | 研究解读列表和详情 |
| `/projects/`、`/projects`、`/projects/index.html` | `/recent-work/` | 三种旧书签均沿用原站目标，一次跳往近期研究。10 个数据项目的新版目录位于 `/datasets/` |
| 10 个 `/project/{标识}/` | 原路径 | 数据项目详情 |
| `/education/`、`/teaching/` | `/education/` | 原 `/teaching/` 跳至首页，新版直接到课程 |
| `/contact/` | 原路径 | 单独的联系方式页 |
| `/apply/`、`/recruitment` | `/join` | 选择博士、博士后或暑期学校后进入 `/join/{指南标识}`。原申请类别及博士问答的片段书签可定位到相应指南 |
| `/news/` | `/news` | 新闻归档 |

双语相册 `/gallery/` 可从首页和主导航进入。照片和研究录像的页内地址分别为 `/gallery/#photos`、`/gallery/#recordings`。旧站的联系书签仍到达 `/contact/`。页脚的简写地址和联系入口都指向 `/contact/`，完整地址、地图和来访照片在该页查看。课程书签继续指向 `/education/`。

原站实际提供过的目录地址均接受无末尾斜杠和 `/index.html` 写法。Jekyll 生成的无扩展名跳转文件也接受原站提供过的 `.html` 写法。成员名录以外另有黄铁军的档案，由成员简介链接进入。原论文题名直接链接论文资源，单篇本地详情使用新版论文地址。[原团队目录](https://brain-inspired-lab.github.io/team/) · [黄铁军档案](https://brain-inspired-lab.github.io/members/tiejun-huang.html) · [原论文库](https://brain-inspired-lab.github.io/papers/)

转往新路径的地址返回 HTTP 308，本地页面保留查询参数。旧论文书签 `/papers/?search=spike&year=2025&lang=en` 到达 `/publications?year=2025&lang=en&q=spike`。同一书签同时传 `q` 和 `search` 时，采用显式的新字段 `q`。浏览器随跳转保留书签中的片段，如 `/members/zhaofei-yu.html#research-program`。旧站用浏览器本地存储切换中英文，新站初访默认中文，也可直接分享带 `?lang=en` 的英文链接。

## 验证

独立个人站以邓志杰版为默认版，原 `/deng/` 下中英文首页、论文、课程、履历的书签定位到根目录下相同语言和栏目，保留查询参数与片段。实验室成员档案的历史入口继续到 `/people/zhaofei-yu`，档案中另有通往新个人主页的入口。[个人站地址与检查方法](../personal-site/README.md)

线上逐一发送 GET 核对 317 个候选地址，231 个可访问，86 个返回 404。可访问地址中有 157 种属于上表的实验室页面，其余 74 种来自模板遗留的课程周表、交通研究及类似跳转。回归测试在独立数据库中导入真实旧站快照，逐个打开这 157 种写法，检查最终路径、状态码和跳转次数。另查带查询参数的书签、后台登录入口及不存在的地址。

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_legacy_urls.py -v
```

映射和回归用例分别在[兼容路由](../src/labsite/legacy_urls.py)和[书签测试](../tests/test_legacy_urls.py)中维护。
