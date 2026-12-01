# 旧站图片的镜像与交接

新版的迁移记录保留原始图片网址。本机实例备有镜像时，应用从同源 `/images/…` 提供对应文件。下次换域名或旧站停止服务后，仍能从新版打开论文配图、成员头像、研究专题和数据集图库。镜像独立于 SQLite，需要随实例备份。

## 准备与核对

在项目根目录运行。Python 标准库即可执行。首次下载需要访问 `raw.githubusercontent.com`。首条命令列出引用栏目、原路径、文件大小与 Git blob ID，可离线使用。

```powershell
$env:YZF_INSTANCE_DIR = Join-Path $PWD 'instance\brain-inspired'
.\.venv\Scripts\python.exe scripts/prepare_legacy_media.py --list
.\.venv\Scripts\python.exe scripts/prepare_legacy_media.py
.\.venv\Scripts\python.exe scripts/prepare_legacy_media.py --verify
```

默认写到该实例的 `legacy-media/`。设置 `YZF_LEGACY_MEDIA_DIR` 可以让脚本和应用共同使用其他目录。检查一份备份可单独传 `--dest 'D:\backups\lab\legacy-media'`。下载中断后重新运行原命令即可。文件逐个验大小和 Git blob 哈希，通过后才替换目标文件。已有且内容正确的文件跳过。离线核验成功时会显示 `191 verified`，发现缺失或内容不符会列出路径并以非零状态退出。

## 快照范围

本版从 10 个迁移 JSON 的中英文记录收集旧域 `/images/` 路径，包括图库中的普通链接和无扩展名文件。190 个不同路径全部在源码和 Pages 发布树中匹配到相同的 Git blob。实际图像合计 **389,717,193 字节，约 372 MiB**。另存原仓 `LICENSE`，共 191 个文件。[源码快照](https://github.com/brain-inspired-lab/brain-inspired-lab.github.io/tree/d1fc3b59a948fcd3c33b9af2a3f04b86b97447d6) · [Pages 发布快照](https://github.com/brain-inspired-lab/brain-inspired-lab.github.io/tree/af03a8b3cd2d0be6f3360c998fb0db7598716bdb) · [本版锁定清单](../scripts/legacy-media-lock.json)

| 栏目数据 | 图数 |
| --- | ---: |
| 论文 | 84 |
| 数据集项目及图库 | 57 |
| 成员 | 26 |
| 近期工作 | 10 |
| 课程 | 4 |
| 站点设置 | 4 |
| 研究方向 | 3 |
| 联系页面等公共信息 | 2 |

40 个 GIF 动画占 335,870,870 字节。最大的 `images/dataset_image/phm_result_2.gif` 为 53,838,425 字节，可据此规划磁盘及静态托管流量。论文库另外引用两幅 PLOS 在线图，仍由期刊提供。保留源链接和原图出处，重新公开部署前按实验室授权范围核对人物照、论文图和机构标志。仓库附 Apache 2.0 许可证，快照中没有逐图许可清单。[仓库许可证](https://github.com/brain-inspired-lab/brain-inspired-lab.github.io/blob/d1fc3b59a948fcd3c33b9af2a3f04b86b97447d6/LICENSE) · [PLOS 原图一](https://journals.plos.org/ploscompbiol/article/figure/image?size=medium&id=10.1371/journal.pcbi.1009640.g001) · [PLOS 原图二](https://journals.plos.org/ploscompbiol/article/figure/image?size=medium&id=10.1371/journal.pcbi.1011019.g001)

## 神经形态脉冲相机

器件图来自旧站“视网膜编解码”研究方向，原图保存在镜像的 `images/Spike Camera.png`。准备好镜像后，在项目虚拟环境中运行 `python scripts/render_spike_camera.py`。脚本按透明通道裁去空白，四周留 8 个原图像素，然后等比缩到 1200 × 532，保留机身原有颜色、朝向和透明背景。操作员可在媒体库选择“神经形态脉冲相机”，作为独立首图使用。[旧站原图](https://brain-inspired-lab.github.io/images/Spike%20Camera.png) · [生成脚本](../scripts/render_spike_camera.py) · [器件图](../public/imagery/spike-camera.webp)

## recVidarReal2019 汽车序列

首页影片与三帧样图取自实验室公开的汽车重建动画。原动画每帧 20 毫秒，有 199 个可完整解码的帧，末尾另有一帧损坏。影片按原演示的速度播放这 199 帧，时长 3.98 秒。原始脉冲序列长 0.2 秒，见[发布方序列表](https://www.pkuml.org/resources/pku-spike-high-speed.html)。封面选用第 67 帧，可见车门上的数字标记，与展开后的第二幅画面一致。“查看采样帧”中的三图依次为第 34、67、134 帧。帧号从 1 开始，表示重建演示的画面序号。准备好镜像后，运行 `python scripts/render_recvidar_sample.py` 生成三帧图。安装 FFmpeg 后运行 `python scripts/render_recvidar_video.py` 生成影片和封面。[原动画](https://brain-inspired-lab.github.io/images/dataset_image/car-100kmh.gif) · [三帧图脚本](../scripts/render_recvidar_sample.py) · [影片与封面脚本](../scripts/render_recvidar_video.py)

数据版权归北京大学视频技术国家工程实验室与数字媒体研究所所有，仅供学术用途。发布方要求使用数据的论文引用 Lin Zhu、Siwei Dong、Tiejun Huang 和 Yonghong Tian 的 *A retina-inspired sampling method for visual texture reconstruction*（ICME 2019）。[数据集与许可](https://www.pkuml.org/resources/pku-spike-high-speed.html)

## WISA 视频重建结果

首页的配对点图取数自 Jing Peng 等发表于 *Neural Networks* 的论文表 1。表中报告不同训练设置下结构相似性（SSIM）的平均值与标准差。图比较 CNN 解码器单独使用和加入 WISA 脉冲表征后的均值，以 0 到 1 为横轴。蝾螈和老虎是用于视觉刺激的两段视频中的对象。[论文表 1，第 5 页](https://eprints.whiterose.ac.uk/id/eprint/229505/1/1-s2.0-S0893608025007439-main.pdf#page=5)

| 视频 | CNN | WISA + CNN |
| --- | ---: | ---: |
| 蝾螈 | 0.5319 | 0.7290 |
| 老虎 | 0.2324 | 0.5459 |

重建图时，在装有 Matplotlib 和 Pillow 的维护环境中执行 `python scripts/render_wisa_ssim.py`。中文版使用微软雅黑或 Noto Sans CJK SC。脚本按四位小数定位，点旁的数字保留三位，写入中英文两张无损 WebP。网站直接提供生成的图片。[绘图脚本](../scripts/render_wisa_ssim.py) · [中文图](../public/imagery/wisa-ssim-zh.webp) · [英文图](../public/imagery/wisa-ssim-en.webp)

## 部署与恢复

将完整的 `legacy-media/` 目录随 SQLite 备份另存，恢复后运行 `--verify`。只需公开其中的 `images/`。保留原路径的大小写、空格和中文，地址中的 `%20` 对应磁盘上的空格。若由静态服务器直接提供图片，应将公开 `/images/` 映射到 `legacy-media/images/`，并为无扩展名的 `images/papers/C-33 Spike-guided Motion Deblurring` 配置 `image/png`。Flask 自带的图片路由识别该文件。可分别打开下列地址检验普通图片、大小写、无后缀和动画，再进入公开详情页检查加载。

- `/images/recent-work/neuromorphic-robustness/core-method.png`
- `/images/team/jiyuan-zhang.JPG`
- `/images/papers/C-33%20Spike-guided%20Motion%20Deblurring`
- `/images/dataset_image/phm_result_2.gif`

若仍有用户收藏 `https://brain-inspired-lab.github.io/images/…` 的绝对链接，需要保留该域原有文件，或在可控制的原域名上配置逐路径重定向。迁移记录增删旧图后，脚本会列出当前记录与锁定清单的差异。维护者可核对新的固定提交，更新脚本中的修订号和清单的对应 Git 对象，再重新镜像。[镜像脚本](../scripts/prepare_legacy_media.py)
