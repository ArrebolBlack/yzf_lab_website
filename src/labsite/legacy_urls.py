"""Permanent same-site redirects for published addresses on the former Jekyll site."""

from urllib.parse import quote_from_bytes, urlencode

from flask import redirect, request


# Frozen source filenames. New CMS records have their own canonical URLs.
MEMBERS = (
    "baoyue-zhang", "bingrui-guo", "changqing-su", "chunyu-he", "jianhao-ding",
    "jiyuan-zhang", "junwei-zhao", "kang-chen", "peng-ma", "qichao-ma",
    "shanshan-jia", "shiyan-chen", "tiejun-huang", "wei-fang", "wenxuan-liu",
    "xinyu-shi", "yanqi-chen", "ye-chen", "yi-lu", "yiting-dong", "zecheng-hao",
    "zhaofei-yu", "zhiyu-pan", "zihan-huang", "zijie-xu", "zirui-chen",
)
PROJECTS = (
    "dense-spike-and-outdoor-spike", "momvidarreal2021", "motvidarreal2020",
    "phm-photo-realistic-high-speed-motion", "pku-spike-stereo-and-spike-kitti",
    "pku-vidar-dvs", "recvidarreal2019", "rssf-real-scenes-with-spike-and-flow",
    "spift-spikingly-flying-things",
    "sses-spike-based-synthetic-validation-dataset-for-extreme-scenarios-in-autonomous-driving",
)
RECENT_WORK = (
    "care-bn-precise-moving-statistics-for-stabilizing-spiking-neural-networks-in-reinforcement-learning",
    "neuromorphic-computing-paradigms-enhance-robustness-through-spiking-neural-networks",
    "usp-gaussian-unifying-spike-based-image-reconstruction-pose-correction-and-gaussian-splatting",
)


def legacy_aliases():
    paths = {"/index.html": "/"}
    # These former directories now have different destinations.
    directories = {
        "/team": "/people", "/papers": "/publications", "/apply": "/join",
        "/news": "/news", "/home": "/", "/teaching": "/education/",
        "/projects": "/recent-work/",
        "/publication_types": "/publications",
    }
    for number in range(1, 7):
        directories[f"/publication-type/{number}"] = "/publications"
    for stem, target in directories.items():
        if stem != target:
            paths[stem] = target
        paths[stem + "/"] = paths[stem + "/index.html"] = target

    # Extensionless Jekyll files and their .html spelling were both served.
    files = {
        "/author": "/people", "/recruitment": "/join",
        "/research_highlights": "/publications",
        "/people": "/people", "/publications": "/publications",
        "/research": "/publications", "/recent-work": "/recent-work/",
    }
    for slug in MEMBERS:
        files[f"/members/{slug}"] = f"/people/{slug}"
    for stem, target in files.items():
        paths[stem + ".html"] = target
        # The former /research.html points to papers. The retired directory moves to the homepage.
        if stem != target and stem not in ("/research", "/recent-work"):
            paths[stem] = target
    paths["/research"] = paths["/research/"] = "/"

    # The public blueprints already handle the pretty URL and its missing slash.
    folders = ["/education/", "/contact/", "/recent-work/"]
    folders.extend(f"/project/{slug}/" for slug in PROJECTS)
    folders.extend(f"/recent-work/{slug}/" for slug in RECENT_WORK)
    for folder in folders:
        paths[folder + "index.html"] = folder
    return paths


def init_app(app):
    aliases = legacy_aliases()

    def legacy_page():
        target = aliases[request.path]
        if target == "/publications" and "search" in request.args:
            params = [(key, value) for key, value in request.args.items(multi=True)
                      if key != "search"]
            if "q" not in request.args:
                params.extend(("q", value) for value in request.args.getlist("search"))
            query = urlencode(params)
        else:
            query = quote_from_bytes(request.query_string, safe="!$&'()*+,-./:;=?@_~%")
        # The browser inherits the old fragment only when Location has no fragment.
        if request.path in {"/research", "/research/"}:
            query = (query + "&" if query else "") + "from=research"
        location = request.script_root + target
        return redirect(location + ("?" + query if query else ""), code=308)

    for path in aliases:
        app.add_url_rule(path, "legacy_page", legacy_page, methods=["GET"])
