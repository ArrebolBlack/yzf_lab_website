import json
import os
import secrets
from pathlib import Path

from . import ROOT, store
from .auth import connection, set_account


def seed_demo():
    """Import explicit fixtures once. Editing, withdrawing or trashing them survives restarts."""
    db = store.get_db()
    with store.writing(db):
        db.execute("CREATE TABLE IF NOT EXISTS imports (name TEXT PRIMARY KEY)")
        if db.execute("SELECT 1 FROM imports WHERE name='legacy-pku-v1'").fetchone():
            raise ValueError("当前实例已导入旧站资料，请用单独的实例目录载入演示数据。")
        if db.execute("SELECT 1 FROM imports WHERE name='demo-v1'").fetchone():
            return False
        with (ROOT / "content" / "demo.json").open(encoding="utf-8") as source:
            fixtures = json.load(source)
        for kind in ("research", "people", "publications", "news", "join", "site"):
            for row in fixtures[kind]:
                if store.get_record(kind, row["slug"]):
                    continue
                store.save_record(kind, row["slug"], row["data"], "publish",
                                  expected_revision=0, actor="demo-import")
        db.execute("INSERT INTO imports(name) VALUES ('demo-v1')")
    return True


def legacy_records():
    """Load the reviewed snapshot. No network access is required to import records."""
    directory = ROOT / "content" / "legacy"
    sources = {"research": "research", "people": "people", "publications": "papers",
               "projects": "projects", "work": "work", "courses": "courses",
               "news": "news", "site": "site", "join": "opportunities"}
    groups = {kind: json.loads((directory / f"{filename}.json").read_text(encoding="utf-8"))
              for kind, filename in sources.items()}
    if len(groups["site"]) != 1 or groups["site"][0]["slug"] != "lab":
        raise ValueError("旧站快照缺少唯一的 lab 设置记录。")
    site = groups["site"][0]["data"]
    community = json.loads((directory / "community-site.json").read_text(encoding="utf-8"))
    for language, fields in community.pop("i18n", {}).items():
        site.setdefault("i18n", {}).setdefault(language, {}).update(fields)
    site.update(community)
    return groups


def seed_legacy():
    """All records, snapshots and their version history appear together or not at all."""
    db = store.get_db()
    with store.writing(db):
        db.execute("CREATE TABLE IF NOT EXISTS imports (name TEXT PRIMARY KEY)")
        if db.execute("SELECT 1 FROM imports WHERE name='legacy-pku-v1'").fetchone():
            return False
        if db.execute("SELECT 1 FROM records LIMIT 1").fetchone():
            raise ValueError("此数据库已有编辑内容。请将 YZF_INSTANCE_DIR 指向一个新目录再导入旧站。")
        groups = legacy_records()
        # Register all stable IDs first so cross-references and co-mentors can resolve.
        for action, revision in (("draft", 0), ("publish", 1)):
            for kind, rows in groups.items():
                for row in rows:
                    slug = row["slug"]
                    try:
                        store.save_record(kind, slug, row["data"], action,
                                          expected_revision=revision, actor="legacy-import")
                    except ValueError as error:
                        raise ValueError(f"{kind}/{slug} 导入失败：{error}") from error
        db.execute("INSERT INTO imports(name) VALUES('legacy-pku-v1')")
    return True


def first_operator(directory):
    with connection() as db:
        if db.execute("SELECT 1 FROM accounts LIMIT 1").fetchone():
            return None
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    password = secrets.token_urlsafe(20)
    credentials = directory / "preview-account.txt"
    descriptor = os.open(credentials, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as output:
            output.write("YZF Lab 本机操作员账号\n用户名 operator\n密码 " + password +
                         "\n\n可用 python manage.py account operator 重设密码。\n")
        set_account("operator", password)
    except Exception:
        credentials.unlink(missing_ok=True)
        raise
    return credentials
