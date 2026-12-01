"""Regenerate content/legacy/papers.json from the historic site's pinned source.

Run after importing the team roster. Pass --source-dir PATH to read the original
site checkout offline. The two homepage selections also have bilingual method
summaries based on their published abstracts.
"""

import argparse
from collections import Counter
from datetime import date
import json
from pathlib import Path
import re
from urllib.parse import quote, unquote, urlsplit
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / "content" / "legacy"
REVISION = "d1fc3b59a948fcd3c33b9af2a3f04b86b97447d6"
SOURCE = f"https://raw.githubusercontent.com/brain-inspired-lab/brain-inspired-lab.github.io/{REVISION}"
SITE = "https://brain-inspired-lab.github.io"
# The CVF proceedings linked by C-16 list ICCV with pages 7905–7914, while the
# archived publisher string named CVPR. The NeurIPS paper linked by C-57 ends
# in "Training"; the old title stopped after "Adversarial". The final two
# authors in that old entry were Jian K. Liu, Tiejun Huang; both the paper PDF
# and publisher index put Huang before Liu. Keep the PDF's spelling and star.
CORRECTIONS = {
    # IEEE's January 2026 issue is volume 48: https://doi.org/10.1109/TPAMI.2025.3610696
    "J-3": {"publisher": "IEEE Transactions on Pattern Analysis and Machine Intelligence. 2026, 48(1): 624-638."},
    "J-31": {"publisher": "Science Advances, 2023, 9(40):eadi1480."},
    # Publisher citation: https://doi.org/10.1371/journal.pcbi.1011019
    "J-34": {"publisher": "PLOS Computational Biology. 2023, 19(4): e1011019."},
    "C-16": {
        "publisher": "Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV), 2025, pp. 7905–7914.",
    },
    "C-49": {"publisher": "Proceedings of the 31st ACM International Conference on Multimedia (ACM MM), 2023."},
    "C-57": {
        "title": "SNN-RAT: Robustness-enhanced Spiking Neural Network through Regularized Adversarial Training",
        "authors": ["Jianhao Ding", "Tong Bu", "Zhaofei Yu*", "Tiejun Huang", "Jian K. Liu"],
    },
}
DIRECTIONS = {
    "Retinal Encoding/Decoding": ["retinal-encoding"],
    "Spiking Neural Networks": ["spiking-networks"],
    "Neuromorphic camera": ["neuromorphic-vision"],
    "Others": [],
}
# Additional resources explicitly linked by the publishers or paper authors.
CODE = {
    "J-3": "https://github.com/Zyj061/snnTracker",
    "J-9": "https://github.com/jiankliu/WISA",
    "C-2": "https://github.com/xuzijie32/CaRe-BN",
    "C-9": "https://github.com/ForestOnTheLand/TTFSFormer",
    "C-10": "https://github.com/hzc1208/Parallel_Conversion",
    "C-11": "https://github.com/h-z-h-cell/ANN-to-SNN-DCGS",
    "J-6": "https://github.com/DingJianhao/SNNEnhancingRobustness",
    "J-31": "https://github.com/fangwei123456/spikingjelly",
    "J-34": "https://github.com/jiankliu/Dendritic-NMDA",
    "J-52": "https://github.com/jiankliu/STNMF-SNN",
    "C-14": "https://github.com/chenkang455/USP-Gaussian",
    "C-52": "https://github.com/hzc1208/ANN2SNN_COS",
    "C-53": "https://github.com/Yanqi-Chen/LATS",
}
PROJECT = {"J-31": "https://spikingjelly.readthedocs.io/"}
# J-34 used a generic placeholder. J-52's legacy PNG contains only CRLF.
# These unmodified figures are published under CC BY 4.0 on the article pages.
PLOS_FIGURES = {
    "J-34": ("NMDA 受体的树突位置与胞体响应", "Dendritic NMDA receptor location and somatic responses"),
    "J-52": ("脉冲触发非负矩阵分解的流程", "Spike-triggered non-negative matrix factorization"),
}
# Short names and summaries for the homepage, based on the published work.
# J-9: https://doi.org/10.1016/j.neunet.2025.107863
# J-3: https://doi.org/10.1109/TPAMI.2025.3610696
# C-4: https://ojs.aaai.org/index.php/AAAI/article/view/37206
# C-3: https://openreview.net/forum?id=LjugJFmItY
HOMEPAGE_FEATURES = {
    "J-9": (
        "WISA",
        "用小波分解视网膜神经元的放电序列，从不同时间尺度的信号重建视频画面。",
        "Wavelets separate retinal spike trains into time scales that a decoder uses to reconstruct video frames.",
    ),
    "J-3": (
        "SNNTracker",
        "网络直接从相机脉冲中定位多个运动目标，再随新脉冲更新各自的轨迹。",
        "The network locates moving objects in a camera's spike stream and updates their tracks as new spikes arrive.",
    ),
    "C-4": (
        "H-MT",
        "ResNet-34 转为脉冲网络后，用八个优化阈值和两个时间步在 ImageNet 上达到 76.28% 的准确率。转换前为 76.42%。",
        "With eight optimised thresholds, a spiking ResNet-34 reached 76.28% accuracy on ImageNet in two time steps. The original network reached 76.42%.",
    ),
    "C-3": (
        "PredNext",
        "让脉冲网络预测另一视图的后续特征，从无标注视频中学习。",
        "Predicting future features across views lets spiking networks learn from unlabelled video.",
    ),
}
# Editorial summaries. The conditions and values below come from the articles,
# including Table 1 in both Peng et al. (WISA) and Zhang et al. (H-MT).
PAPER_SUMMARIES = {
    "J-9": (
        "只统计放电次数，会丢失脉冲出现的先后信息。WISA 用小波将放电序列分解到不同时间尺度，学习增强各尺度的信号，再交给卷积网络重建图像。在蝾螈和老虎两段视频的实验中，相比单用卷积网络，重建画面的平均结构相似度（SSIM）分别从 0.532 升至 0.729、从 0.232 升至 0.546。",
        "Counting spikes discards their timing. WISA separates a spike train into several time scales, learns to enhance the signal at each scale, and passes it to a convolutional decoder. On recordings made during the salamander and tiger videos, mean structural similarity (SSIM) rose from 0.532 to 0.729 and from 0.232 to 0.546, respectively, compared with the convolutional decoder alone.",
    ),
    "C-4": (
        "将人工神经网络转为脉冲网络时，神经元在有限的时间步内可能积累未释放的膜电位。H-MT 为每个神经元设置多个发放阈值，并优化阈值以减小转换误差。在 ImageNet 上，使用八个优化阈值的 ResNet-34 用两个时间步取得 76.28% 的分类准确率，转换前为 76.42%。",
        "When a trained network is converted to spikes, membrane potential can build up faster than neurons can discharge it. H-MT assigns each neuron several firing thresholds and optimises their values to reduce conversion error. On ImageNet, a converted ResNet-34 with eight optimised thresholds reached 76.28% accuracy in two time steps. The original network reached 76.42%.",
    ),
    "J-3": (
        "从脉冲相机的信号重建一帧图像需要时间。SNNTracker 直接在原始脉冲流上运行，用动态神经场检测目标，并根据脉冲到达的时刻在线学习各自的运动轨迹。作者用实拍序列测试了多目标跟踪，其中涵盖目标快速旋转、相互遮挡和光照变化的情形。",
        "Reconstructing a frame from camera spikes takes time. SNNTracker operates on the incoming spike stream. A dynamic neural field detects objects, and a second network uses spike timing to learn their trajectories online. The authors tested the tracker on real recordings that included rapid rotation, occlusion and changing illumination.",
    ),
}
# Exact PDF URLs from the paper landing pages or authors' citation metadata.
PUBLISHER_PDF = {
    "C-8": "https://openaccess.thecvf.com/content/ICCV2025/papers/Zheng_SpiLiFormer_Enhancing_Spiking_Transformers_with_Lateral_Inhibition_ICCV_2025_paper.pdf",
    "C-9": "https://raw.githubusercontent.com/mlresearch/v267/main/assets/zhao25n/zhao25n.pdf",
    "C-10": "https://raw.githubusercontent.com/mlresearch/v267/main/assets/hao25c/hao25c.pdf",
    "C-11": "https://raw.githubusercontent.com/mlresearch/v267/main/assets/huang25i/huang25i.pdf",
    "C-14": "https://openaccess.thecvf.com/content/CVPR2025/papers/Chen_USP-Gaussian_Unifying_Spike-based_Image_Reconstruction_Pose_Correction_and_Gaussian_Splatting_CVPR_2025_paper.pdf",
    "C-16": "https://openaccess.thecvf.com/content/ICCV2025/papers/Yang_SpikeDiff_Zero-shot_High-Quality_Video_Reconstruction_from_Chromatic_Spike_Camera_and_ICCV_2025_paper.pdf",
    "C-18": "https://proceedings.neurips.cc/paper_files/paper/2024/file/b8bf2c0dd0b48511889b7d3b2c5fc8f5-Paper-Conference.pdf",
    "C-19": "https://proceedings.neurips.cc/paper_files/paper/2024/file/4fe1859112230a032c7143a9adc3be78-Paper-Conference.pdf",
    "C-20": "https://proceedings.neurips.cc/paper_files/paper/2024/file/137101016144540ed3191dc2b02f09a5-Paper-Conference.pdf",
    "C-21": "https://proceedings.neurips.cc/paper_files/paper/2024/file/7280f65ed571b7b28321f2c7cf4c60c8-Paper-Conference.pdf",
    "C-27": "https://raw.githubusercontent.com/mlresearch/v235/main/assets/wang24ci/wang24ci.pdf",
    "C-28": "https://raw.githubusercontent.com/mlresearch/v235/main/assets/ding24e/ding24e.pdf",
    "C-45": "https://proceedings.neurips.cc/paper_files/paper/2023/file/cde874a797a8300da693d5e412b7fdc0-Paper-Conference.pdf",
    "C-52": "https://arxiv.org/pdf/2302.10685",
    "C-53": "https://arxiv.org/pdf/2302.13019",
    "C-57": "https://proceedings.neurips.cc/paper_files/paper/2022/file/9cf904c86cc5f9ac95646c07d2cfa241-Paper-Conference.pdf",
    "C-59": "https://proceedings.neurips.cc/paper_files/paper/2022/file/de2ad3ed44ee4e675b3be42aa0b615d0-Paper-Conference.pdf",
    "C-62": "https://proceedings.mlr.press/v162/chen22ac/chen22ac.pdf",
    "C-63": "https://ijcai.org/proceedings/2022/0396.pdf",
    "C-69": "https://proceedings.neurips.cc/paper_files/paper/2021/file/afe434653a898da20044041262b3ac74-Paper.pdf",
    "C-70": "https://openaccess.thecvf.com/content/ICCV2021/papers/Fang_Incorporating_Learnable_Membrane_Time_Constant_To_Enhance_Learning_of_Spiking_ICCV_2021_paper.pdf",
    "C-71": "https://openaccess.thecvf.com/content/CVPR2021/papers/Zheng_High-Speed_Image_Reconstruction_Through_Short-Term_Plasticity_for_Spiking_Cameras_CVPR_2021_paper.pdf",
    "C-72": "https://ijcai.org/proceedings/2021/0321.pdf",
    "C-73": "https://ijcai.org/proceedings/2021/0236.pdf",
    "J-31": "https://www.science.org/doi/pdf/10.1126/sciadv.adi1480",
}
# Publication DOIs verified against publisher/registration metadata by title
# and author, including articles whose source link leads to a conference page.
REGISTERED_DOIS = {
    "J-5": "10.1038/s41467-025-66226-5",
    "J-6": "10.1038/s41467-025-65197-x",
    "J-9": "10.1016/j.neunet.2025.107863",
    "J-21": "10.1038/s41551-023-01137-8",
    "J-29": "10.1016/j.xpro.2023.102722",
    "J-33": "10.1016/j.eng.2022.01.012",
    "J-40": "10.1109/tip.2022.3228168",
    "J-43": "10.1016/j.patter.2022.100463",
    "J-44": "10.1016/j.patter.2021.100424",
    "J-45": "10.1162/neco_a_01498",
    "J-53": "10.1016/j.patter.2021.100350",
    "C-6": "10.52202/085713-5700",
    "C-7": "10.52202/085713-5316",
    "C-8": "10.1109/iccv51701.2025.02275",
    "C-13": "10.1109/cvpr52734.2025.02271",
    "C-14": "10.1109/cvpr52734.2025.01548",
    "C-16": "10.1109/iccv51701.2025.00741",
    "C-17": "10.1609/aaai.v39i2.32207",
    "C-18": "10.52202/079017-3233",
    "C-19": "10.52202/079017-1437",
    "C-20": "10.52202/079017-0322",
    "C-21": "10.52202/079017-2004",
    "C-30": "10.1109/cvpr52733.2024.00272",
    "C-31": "10.1109/cvpr52733.2024.00536",
    "C-33": "10.1109/cvpr52733.2024.02366",
    "C-41": "10.1609/aaai.v38i1.27804",
    "C-42": "10.1609/aaai.v38i1.27820",
    "C-43": "10.1609/aaai.v38i7.28579",
    "C-45": "10.52202/075280-2851",
    "C-50": "10.1109/cvpr52729.2023.00763",
    "C-51": "10.1109/cvpr52729.2023.01593",
    "C-54": "10.1609/aaai.v37i1.25108",
    "C-55": "10.1609/aaai.v37i1.25085",
    "C-56": "10.1609/aaai.v37i1.25071",
    "C-57": "10.52202/068431-1797",
    "C-58": "10.52202/068431-2213",
    "C-59": "10.52202/068431-2491",
    "C-63": "10.24963/ijcai.2022/396",
    "C-67": "10.1609/aaai.v36i1.19874",
    "C-68": "10.1609/aaai.v36i1.19931",
    "C-70": "10.1109/iccv48922.2021.00266",
    "C-71": "10.1109/cvpr46437.2021.00629",
    "C-72": "10.24963/ijcai.2021/321",
    "C-73": "10.24963/ijcai.2021/236",
}


def read_source(path, directory):
    if directory:
        return (directory / path).read_text(encoding="utf-8")
    with urlopen(f"{SOURCE}/{path}", timeout=30) as response:
        return response.read().decode("utf-8")


def citations(text):
    """Read the fixed source's flat YAML records and verbatim author strings."""
    records = []
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith("- id: "):
            record = {"id": line[6:].strip(), "authors": []}
            records.append(record)
        elif line.startswith("  - "):
            record["authors"].append(line[4:].strip())
        else:
            field = re.fullmatch(r"  ([a-z]+): *(.*)", line)
            if not field:
                raise ValueError(f"Unexpected citation source line {line!r}")
            key, value = field.groups()
            if key == "authors" and not value:
                continue
            value = value.strip()
            if value.startswith("'") and value.endswith("'"):
                value = value[1:-1].replace("''", "'")
            record[key] = value
    return records


def venue_rules(template):
    # Preserve the precedence and exact abbreviated strings in citation.html.
    pattern = r'publisher_downcase contains "([^"]+)" %\}\s*\{% assign venue_short = "([^"]+)"'
    rules = re.findall(pattern, template)
    if not rules:
        raise ValueError("Source venue rules could not be read.")
    return rules


def author_index(roster):
    index = {}
    for row in roster:
        name = row["data"]["english_name"].casefold()
        # A duplicate public name is not enough to identify either member.
        index[name] = "" if name in index else row["slug"]
    return index


def resources(paper):
    url = paper["link"]
    target = urlsplit(url)
    direct_pdf = target.path.lower().endswith(".pdf") or target.path == "/pdf"
    links = [{"label": "PDF" if direct_pdf else "原文", "url": url}]
    if pdf := PUBLISHER_PDF.get(paper["id"]):
        links.append({"label": "PDF", "url": pdf})
    if code := paper.get("code") or CODE.get(paper["id"]):
        links.append({"label": "代码", "url": code})
    if project := PROJECT.get(paper["id"]):
        links.append({"label": "项目", "url": project})
    return links


def convert(paper, venues, members):
    paper = paper | CORRECTIONS.get(paper["id"], {})
    authors = []
    for name in paper["authors"]:
        lookup = name.rstrip("*†").strip().casefold()
        authors.append({"name": name, "member": members.get(lookup, "")})
    venue = paper["publisher"]
    topic = paper.get("topic", "Others")
    data = {
        "title": paper["title"],
        "authors": authors,
        "year": date.fromisoformat(paper["date"]).year,
        "venue": venue,
        "venue_short": next((short for term, short in venues if term in venue.casefold()), venue),
        "topic": topic,
        "directions": DIRECTIONS[topic],
        "stage": "已发表",
        "links": resources(paper),
    }
    source_doi = re.search(r"10\.\d{4,9}/[^?&#\s]+", unquote(paper["link"]), re.I)
    doi = source_doi.group().lower() if source_doi else REGISTERED_DOIS.get(paper["id"])
    if doi:
        data["doi"] = doi
    if figure := PLOS_FIGURES.get(paper["id"]):
        figure_doi = doi + ".g001"
        data["image_url"] = ("https://journals.plos.org/ploscompbiol/article/figure/image"
                             f"?size=medium&id={figure_doi}")
        authors = ", ".join(name.rstrip("*†") for name in paper["authors"])
        credit = f"© {data['year']} {authors}. PLOS Computational Biology · CC BY 4.0."
        data["image_caption"] = f"图 1 · {figure[0]}。{credit}"
        data["i18n"] = {"en": {"image_caption": f"Fig. 1 · {figure[1]}. {credit}"}}
        data["links"].extend([
            {"label": "Fig. 1", "url": f"https://doi.org/{figure_doi}"},
            {"label": "CC BY 4.0", "url": "https://creativecommons.org/licenses/by/4.0/"},
        ])
    elif path := paper.get("image"):
        data["image_url"] = SITE + quote(path)
    if feature := HOMEPAGE_FEATURES.get(paper["id"]):
        name, contribution, english = feature
        data.update(display_title=name, contribution=contribution)
        data.setdefault("i18n", {}).setdefault("en", {}).update(display_title=name, contribution=english)
    if summary := PAPER_SUMMARIES.get(paper["id"]):
        data["summary"], english_summary = summary
        data.setdefault("i18n", {}).setdefault("en", {})["summary"] = english_summary
    if paper["id"] == "J-9":
        data["result_image"] = "/static/imagery/wisa-ssim-zh.webp"
        data["result_caption"] = "两段刺激影片的平均重建相似度（SSIM）。数据取自 Peng 等，Neural Networks，2025，表 1。"
        data["i18n"]["en"].update(
            result_image="/static/imagery/wisa-ssim-en.webp",
            result_caption="Mean reconstruction SSIM for two stimulus clips. Data from Table 1 of Peng et al., Neural Networks (2025).",
        )
    return {"slug": paper["id"].lower(), "data": data}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, help="offline checkout of " + REVISION)
    parser.add_argument("--people", type=Path, default=LEGACY / "people.json")
    parser.add_argument("--output", type=Path, default=LEGACY / "papers.json")
    args = parser.parse_args()
    members = author_index(json.loads(args.people.read_text(encoding="utf-8")))
    source = citations(read_source("_data/citations.yaml", args.source_dir))
    venues = venue_rules(read_source("_includes/citation.html", args.source_dir))
    # papers/index.md filters the source table to the years 2021 through 2099.
    rows = [convert(p, venues, members) for p in source if "2021" <= p["date"][:4] < "2100"]
    years = Counter(r["data"]["year"] for r in rows)
    if years != {2026: 5, 2025: 18, 2024: 24, 2023: 16, 2022: 16, 2021: 7}:
        raise ValueError(f"Source differs from the public archive at {REVISION}: {years}")
    if len({r["slug"] for r in rows}) != len(rows):
        raise ValueError("Duplicate source paper ID")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8", newline="\n")
    print(f"Wrote {len(rows)} papers to {args.output}")


if __name__ == "__main__":
    main()
