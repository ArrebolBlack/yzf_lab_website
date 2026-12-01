"""Build the people fixture from a local checkout of the public legacy website.

The reviewed source is brain-inspired-lab/brain-inspired-lab.github.io at
d1fc3b59a948fcd3c33b9af2a3f04b86b97447d6. The published site loads
assets/lang.json after rendering the English front matter. Keep independently
written career summaries in legacy_people_notes.json. Portraits link to the
lab's original public files. No portrait files are redistributed.

For fixture maintenance only (PyYAML is needed to read Jekyll front matter):
    python scripts/import_legacy_people.py PATH_TO_LEGACY_CHECKOUT
"""

import argparse
import json
from pathlib import Path
import re
from urllib.parse import urljoin

try:
    import yaml
except ModuleNotFoundError:
    raise SystemExit("Install PyYAML in the migration environment to read the legacy front matter.")


ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://brain-inspired-lab.github.io/"
ROLES = {
    "assistant-professor": "负责人", "pi": "教师", "phd": "博士生", "master": "硕士生",
    "undergraduate": "本科生", "postdoc": "博士后", "alumni": "其他",
}

# Relationships appear in the member's public biography. Do not infer lab
# membership or supervision solely from a role or shared publications.
MENTORS = {
    "changqing-su": "zhaofei-yu", "shiyan-chen": "zhaofei-yu",
    "chunyu-he": "tiejun-huang", "kang-chen": "tiejun-huang", "junwei-zhao": "tiejun-huang",
}
DIRECTIONS = {
    "spiking-networks": {
        "zhaofei-yu", "zirui-chen", "zijie-xu", "zhiyu-pan", "zecheng-hao", "yiting-dong",
        "yi-lu", "xinyu-shi", "yanqi-chen", "wei-fang", "jianhao-ding",
    },
    "neuromorphic-vision": {
        "zhaofei-yu", "baoyue-zhang", "bingrui-guo", "changqing-su", "chunyu-he",
        "jiyuan-zhang", "junwei-zhao", "kang-chen", "peng-ma", "qichao-ma",
        "shiyan-chen", "wenxuan-liu",
    },
}

# Use an independently translated account where the static page and its
# translation disagree, or where the original has no Chinese strings.
REVIEWED_FIELDS = {
    "chunyu-he": {
        "interests": ("脉冲图像重建、神经形态视觉", "Spike image reconstruction and neuromorphic vision"),
    },
    "kang-chen": {
        "education": ("武汉大学，学士\n北京大学，博士在读",
                      "Wuhan University, bachelor's degree\nPeking University, doctoral studies"),
    },
    "tiejun-huang": {
        "name": ("黄铁军", "Tiejun Huang"),
        "position": ("教授", "Professor"),
        "interests": ("视觉信息处理、类脑智能", "Visual information processing and brain-inspired intelligence"),
        "education": (
            "1995–1998 · 华中理工大学，模式识别与智能系统博士\n"
            "1992–1995 · 武汉工业大学，工业自动化硕士\n1988–1992 · 武汉工业大学，计算机应用学士",
            "1995–1998 · Doctorate in pattern recognition and intelligent systems, Huazhong University of Science and Technology\n"
            "1992–1995 · Master's degree in industrial automation, Wuhan University of Technology\n"
            "1988–1992 · Bachelor's degree in computer applications, Wuhan University of Technology",
        ),
        "affiliations": (
            "北京智源人工智能研究院院长\n北京大学数字媒体研究所所长\n视频与视觉技术国家工程研究中心常务副主任",
            "President, Beijing Academy of Artificial Intelligence\nDirector, Institute of Digital Media, Peking University\n"
            "Executive Deputy Director, National Engineering Research Center for Video and Visual Technology",
        ),
    },
    "zhaofei-yu": {
        "interests": ("脉冲神经网络、脑启发计算与神经形态视觉",
                      "Spiking neural networks, brain-inspired computing and neuromorphic vision"),
    },
    "yanqi-chen": {
        # The alumni card and biography confirm a completed PhD; an older
        # position string on the same page still calls this person a student.
        "position": ("博士", "PhD"),
    },
}


def clean(value):
    return re.sub(r"<[^>]*>", "", value).strip().strip('"').strip()


def translated(value, catalog):
    key = re.search(r'data-i18n="([^"]+)"', value)
    return clean(catalog.get(key[1].strip(), value) if key else value)


def program_list(body, catalog):
    projects = []
    for card in re.findall(r'<article class="research-card">(.*?)</article>', body, flags=re.S):
        fields = {}
        for key, text in re.findall(r'data-i18n="([^"]+)"[^>]*>([^<]*)<', card):
            if re.search(r" r\d+ ", key):
                fields[key.rsplit(" ", 1)[1]] = clean(catalog.get(key, text))
        projects.append(" · ".join(fields[k] for k in ("project", "period", "role", "funding")))
    return "\n".join(projects)


def localized_fields(member, body, catalog):
    name = clean(member["name"])
    result = {
        "name": catalog.get(f"{name} name", name),
        "position": translated(member["position"], catalog),
        "interests": translated(member["brief-position"], catalog),
        "education": "\n".join(translated(item, catalog) for item in member["education"]),
    }
    if member.get("affiliations"):
        result["affiliations"] = "\n".join(translated(item, catalog) for item in member["affiliations"])
    programs = program_list(body, catalog)
    if programs:
        result["programs"] = programs
    return result


def contact_fields(slug, member):
    result = {}
    resources = []
    for kind, value in member["links"].items():
        # These three archived profiles share contact details whose owner is unconfirmed.
        if slug in {"chunyu-he", "peng-ma", "kang-chen"} and (kind, value) in {
            ("email", "hcypkuwork@icloud.com"), ("github", "hcypkuwork"),
        }:
            continue
        if kind == "email":
            result["email"] = value
        elif kind in {"website", "home-page"}:
            result["website"] = value
        elif kind == "github" and ".github.io" in value:
            result["website"] = "https://" + value.removeprefix("https://").rstrip("/") + "/"
        elif kind == "github":
            resources.append({"label": "GitHub", "url": urljoin("https://github.com/", value)})
        elif kind == "google-scholar":
            resources.append({"label": "Google Scholar", "url": "https://scholar.google.com/citations?user=" + value})
        elif kind == "scholar":
            resources.append({"label": "Google Scholar", "url": value})
        else:
            raise ValueError(f"Review unknown public contact type {kind!r} for {member['name']}")
    if resources:
        result["links"] = resources
    return result


def make_record(path, languages, notes):
    _, front_matter, body = path.read_text(encoding="utf-8").split("---", 2)
    member = yaml.safe_load(front_matter)
    slug = path.stem
    zh, en = (localized_fields(member, body, languages[locale]) for locale in ("zh", "en"))
    facts = {**notes[slug], **REVIEWED_FIELDS.get(slug, {})}
    for key, value in facts.items():
        if key in ("start_year", "end_year"):
            zh[key] = value
        else:
            zh[key], en[key] = value
    role = member["role"]
    status = "affiliate" if slug == "tiejun-huang" else "alumni" if role == "alumni" else "current"
    data = {
        **zh,
        "english_name": en["name"],
        "role": ROLES[role],
        "membership": status,
        "directions": [key for key, members in DIRECTIONS.items() if slug in members],
        "source_url": urljoin(ORIGIN, f"members/{slug}.html"),
        "portrait_url": urljoin(ORIGIN, member["image"]),
        **contact_fields(slug, member),
        "i18n": {"en": en},
    }
    if slug in MENTORS:
        data["mentors"] = [MENTORS[slug]]
    return {"slug": slug, "data": data}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "content/legacy/people.json")
    args = parser.parse_args()
    languages = json.loads((args.checkout / "assets/lang.json").read_text(encoding="utf-8"))
    notes = json.loads(Path(__file__).with_name("legacy_people_notes.json").read_text(encoding="utf-8"))
    profiles = sorted((args.checkout / "_members").glob("*.md"))
    if {path.stem for path in profiles} != set(notes):
        raise SystemExit("The legacy directory has changed. Review the roster and bilingual notes before importing.")
    records = [make_record(path, languages, notes) for path in profiles]
    # Referenced faculty must be published before the students who link to them.
    records.sort(key=lambda r: (r["slug"] not in MENTORS.values(), r["slug"]))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(records)} profiles to {args.output}")


if __name__ == "__main__":
    main()
