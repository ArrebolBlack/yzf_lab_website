"""Transactional storage for editorial drafts, public snapshots, and history."""

import json
import re
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from flask import current_app, g

from .schema import KINDS, StoreError, ValidationError, normalize_content, rewrite_references


SCHEMA = """
CREATE TABLE IF NOT EXISTS records (
    id INTEGER PRIMARY KEY,
    kind TEXT NOT NULL,
    slug TEXT NOT NULL,
    revision INTEGER NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('draft', 'published', 'withdrawn', 'trash')),
    draft_json TEXT NOT NULL,
    public_json TEXT,
    draft_doi TEXT,
    public_doi TEXT,
    first_published_at TEXT,
    public_updated_at TEXT,
    public_revision INTEGER,
    updated_at TEXT NOT NULL,
    updated_by TEXT NOT NULL,
    UNIQUE (kind, slug),
    CHECK ((status = 'published') = (public_json IS NOT NULL))
);
CREATE INDEX IF NOT EXISTS records_draft_doi ON records(draft_doi) WHERE draft_doi IS NOT NULL;
CREATE INDEX IF NOT EXISTS records_public_doi ON records(public_doi) WHERE public_doi IS NOT NULL;
CREATE TABLE IF NOT EXISTS versions (
    id INTEGER PRIMARY KEY,
    record_id INTEGER NOT NULL REFERENCES records(id),
    revision INTEGER NOT NULL,
    action TEXT NOT NULL,
    data_json TEXT NOT NULL,
    actor TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE (record_id, revision)
);
CREATE TABLE IF NOT EXISTS slug_names (
    kind TEXT NOT NULL,
    slug TEXT NOT NULL,
    record_id INTEGER NOT NULL REFERENCES records(id),
    PRIMARY KEY (kind, slug)
);
"""


class ConflictError(StoreError):
    """The editor must reload the current record before applying a change."""


class DuplicateDOIError(ValidationError):
    def __init__(self, slug):
        self.slug = slug
        super().__init__("此 DOI 已由另一条论文记录使用，请打开已有记录核对。", "doi")


def init_app(app):
    # A named in-memory database survives request teardown while this app exists.
    if str(app.config["DATABASE"]) == ":memory:":
        uri = f"file:labsite-{uuid4().hex}?mode=memory&cache=shared"
        app.extensions["store_memory"] = (uri, sqlite3.connect(uri, uri=True))
    app.teardown_appcontext(_close_db)


def get_db():
    if "labsite_db" not in g:
        path = str(current_app.config["DATABASE"])
        if path == ":memory:" and "store_memory" in current_app.extensions:
            path = current_app.extensions["store_memory"][0]
        elif path != ":memory:" and not path.startswith("file:"):
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path, uri=path.startswith("file:"), isolation_level=None, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        g.labsite_db = db
    return g.labsite_db


def _close_db(_error=None):
    db = g.pop("labsite_db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.execute("PRAGMA journal_mode=WAL")
    db.executescript(SCHEMA)


def _check_kind(kind):
    if kind not in KINDS:
        raise ValidationError("请选择有效的内容栏目。")


def _check_slug(kind, slug):
    if not isinstance(slug, str) or not re.fullmatch(r"[\w-]{1,120}", slug) or not any(c.isalnum() for c in slug):
        raise ValidationError("地址标识可填写 1–120 个字母、数字、汉字、短横线或下划线。", "slug")
    if kind == "site" and slug != "lab":
        raise ValidationError("站点设置使用固定标识 lab。", "slug")


def _aliases(db):
    rows = db.execute("""
        SELECT n.kind, n.slug AS original, r.slug AS current
          FROM slug_names AS n JOIN records AS r ON r.id = n.record_id
         WHERE n.slug != r.slug
    """)
    return {(row["kind"], row["original"]): row["current"] for row in rows}


def _data_view(kind, raw, aliases):
    data = json.loads(raw)
    if aliases:
        rewrite_references(kind, data, lambda target, slug, field: aliases.get((target, slug), slug))
    return data


def _as_json(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True)


def _record_view(row, public, aliases):
    record = {
        "kind": row["kind"],
        "slug": row["slug"],
        "revision": row["public_revision"] if public else row["revision"],
        "status": row["status"],
        "data": _data_view(row["kind"], row["public_json"] if public else row["draft_json"], aliases),
        "published_at": row["first_published_at"],
        "updated_at": row["public_updated_at"] if public else row["updated_at"],
    }
    if not public:
        record["updated_by"] = row["updated_by"]
        record["has_draft"] = row["draft_json"] != row["public_json"]
    return record


def records(kind, public=False):
    """Return all editorial records (including trash), or just currently public ones."""
    _check_kind(kind)
    db = get_db()
    sql = "SELECT * FROM records WHERE kind = ?"
    if public:
        sql += " AND status = 'published'"
    aliases = _aliases(db)
    rows = db.execute(sql + " ORDER BY slug", (kind,))
    return [_record_view(row, public, aliases) for row in rows]


def get_record(kind, slug, public=False):
    _check_kind(kind)
    db = get_db()
    row = db.execute("SELECT * FROM records WHERE kind = ? AND slug = ?", (kind, slug)).fetchone()
    if row is None or (public and row["status"] != "published"):
        return None
    return _record_view(row, public, _aliases(db))


def versions(kind, slug):
    _check_kind(kind)
    db = get_db()
    aliases = _aliases(db)
    rows = db.execute("""
        SELECT v.id, v.revision, v.action, v.data_json, v.actor, v.created_at
          FROM versions AS v JOIN records AS r ON r.id = v.record_id
         WHERE r.kind = ? AND r.slug = ? ORDER BY v.revision DESC
    """, (kind, slug))
    return [
        dict(id=row["id"], version_id=row["id"], revision=row["revision"], action=row["action"],
             data=_data_view(kind, row["data_json"], aliases), actor=row["actor"], created_at=row["created_at"])
        for row in rows
    ]


def _verify_publication(db, kind, data, current_slug, new_slug):
    def resolve(target_kind, slug, field):
        target = db.execute("""
            SELECT r.slug, r.draft_json, r.public_json FROM slug_names AS n
              JOIN records AS r ON r.id = n.record_id
             WHERE n.kind = ? AND n.slug = ?
        """, (target_kind, slug)).fetchone()
        if target is None:
            raise ValidationError(f"关联记录「{slug}」不存在，请重新选择。", field)
        if field == "featured_papers" and not json.loads(target["public_json"] or target["draft_json"]).get("contribution"):
            raise ValidationError(f"请先为代表论文「{slug}」填写并确认一句贡献说明。", field)
        if field == "representative_paper":
            # A draft target can be linked before first publication, including during
            # a bulk import. A published paper's private edits never change eligibility.
            paper = _data_view("publications", target["public_json"] or target["draft_json"], _aliases(db))
            if {current_slug, new_slug}.isdisjoint(paper.get("directions", [])):
                raise ValidationError("请先在该论文的「关联方向」中选择本方向，并发布已有公开版本的更改。", field)
        return target["slug"]

    rewrite_references(kind, data, resolve)
    if kind == "join" and not (data.get("advisory") or data.get("email") or data.get("url")):
        site = db.execute("SELECT public_json FROM records WHERE kind='site' AND slug='lab'").fetchone()
        if site is None or not site["public_json"] or not json.loads(site["public_json"]).get("email"):
            raise ValidationError("请填写投递邮箱、申请入口，或先发布站点设置中的公共邮箱。", "email")


def _verify_media(db, kind, data):
    from .media import image_references

    needed = {path[7:]: field for field, path in image_references(kind, data) if path.startswith("/media/")}
    if not needed:
        return
    has_table = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='assets'").fetchone()
    for asset_id, field in needed.items():
        if not has_table or not db.execute("SELECT 1 FROM assets WHERE id=?", (asset_id,)).fetchone():
            raise ValidationError("选中的媒体不存在，请重新上传或选择。", field)


def _taken_name(db, kind, slug, record_id):
    row = db.execute("SELECT record_id FROM slug_names WHERE kind=? AND slug=?", (kind, slug)).fetchone()
    return row is not None and row["record_id"] != record_id


def _check_doi(db, record_id, doi):
    if doi:
        existing = db.execute("""
            SELECT slug FROM records WHERE kind='publications' AND id IS NOT ?
             AND (draft_doi = ? OR public_doi = ?) LIMIT 1
        """, (record_id, doi, doi)).fetchone()
        if existing:
            raise DuplicateDOIError(existing["slug"])


def _check_transition(row, action):
    if row is None:
        if action not in ("draft", "publish"):
            raise ValidationError("记录不存在，请先保存草稿。")
        return
    if row["status"] == "trash" and action != "restore":
        raise ValidationError("请先从回收站恢复此记录。")
    if action == "restore" and row["status"] != "trash":
        raise ValidationError("仅回收站内的记录可以恢复。")
    if action == "withdraw" and row["status"] != "published":
        raise ValidationError("此记录当前未公开。")


def _revision_number(value):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (str, int)) or not re.fullmatch(r"[0-9]{1,18}", str(value)):
        raise ValidationError("版本号无效，请重新打开编辑页。")
    return int(value)


def _prepare_edit(db, kind, slug, data, action, row, expected):
    revision = row["revision"] if row else 0
    current_slug = row["slug"] if row else slug
    new_slug = data.get("slug", slug) if action in ("draft", "publish") else slug
    _check_slug(kind, new_slug)
    if current_slug != slug and expected == 0:
        raise ValidationError("此地址标识已被其他记录使用，请更换。", "slug")
    stale = expected is not None and expected != revision
    can_replay = (
        action == "publish" and row is not None and new_slug == current_slug
        and row["public_revision"] == revision and expected in (None, revision, revision - 1)
    )
    conflict = ConflictError("记录已被修改，请保留当前输入，核对最新版本后再提交。")
    if (stale or current_slug != slug) and not can_replay:
        raise conflict
    if _taken_name(db, kind, new_slug, row["id"] if row else None):
        raise ValidationError("此地址标识已被其他记录使用，请更换。", "slug")
    if row and new_slug != current_slug and row["first_published_at"]:
        raise ValidationError("已发布过的记录须保留原地址标识。", "slug")
    _check_transition(row, action)
    if action not in ("draft", "publish"):
        return new_slug, None, False
    supplied = {key: value for key, value in data.items() if key != "slug"}
    try:
        payload = normalize_content(kind, supplied, publishing=(action == "publish"))
    except ValidationError:
        if stale:
            raise conflict from None
        raise
    aliases = _aliases(db)
    if aliases:
        rewrite_references(kind, payload, lambda target, ref, field: aliases.get((target, ref), ref))
    if can_replay and payload == _data_view(kind, row["public_json"], aliases):
        return new_slug, payload, True
    if stale or current_slug != slug:
        raise conflict
    return new_slug, payload, False


@contextmanager
def writing(db):
    """Own the transaction or isolate one edit inside an atomic multi-record import."""
    if not db.in_transaction:
        with db:
            db.execute("BEGIN IMMEDIATE")
            yield
        return
    db.execute("SAVEPOINT edit_record")
    try:
        yield
    except BaseException:
        db.execute("ROLLBACK TO edit_record")
        raise
    finally:
        db.execute("RELEASE edit_record")


def save_record(kind, slug, data, action, expected_revision=None, actor="operator"):
    """Atomically update one draft and, only on publish, its independent public snapshot."""
    _check_kind(kind)
    _check_slug(kind, slug)
    if action not in ("draft", "publish", "withdraw", "trash", "restore", "version"):
        raise ValidationError("未知的内容操作。")
    if not isinstance(data, dict):
        raise ValidationError("请提交有效的内容字段。")
    expected = _revision_number(expected_revision)
    if not isinstance(actor, str) or not actor.strip():
        raise ValidationError("无法记录编辑者，请重新登录。")

    db = get_db()
    with writing(db):
        row = db.execute("""
            SELECT r.* FROM slug_names AS n JOIN records AS r ON r.id = n.record_id
             WHERE n.kind = ? AND n.slug = ?
        """, (kind, slug)).fetchone()
        new_slug, payload, replay = _prepare_edit(db, kind, slug, data, action, row, expected)
        if replay:
            return _record_view(row, False, _aliases(db))
        record_id = row["id"] if row else None
        revision = row["revision"] + 1 if row else 1
        status = row["status"] if row else "draft"
        published = row["public_json"] if row else None
        first_at = row["first_published_at"] if row else None
        public_at = row["public_updated_at"] if row else None
        public_revision = row["public_revision"] if row else None
        now = datetime.now(timezone.utc).isoformat(timespec="microseconds")

        if action == "version":
            old = db.execute("SELECT data_json FROM versions WHERE id=? AND record_id=?",
                             (_revision_number(data.get("version_id")), record_id)).fetchone()
            if old is None:
                raise ValidationError("未找到此记录的指定版本。")
            payload = json.loads(old["data_json"])
            if status != "published":
                status = "draft"
        elif action == "publish":
            _verify_publication(db, kind, payload, slug, new_slug)
            published, first_at, public_at, public_revision = _as_json(payload), first_at or now, now, revision
            status = "published"
        elif action in ("withdraw", "trash", "restore"):
            status = {"withdraw": "withdrawn", "trash": "trash", "restore": "draft"}[action]
            published, public_at, public_revision = None, None, None

        if payload is None:
            payload = json.loads(row["draft_json"])
        raw = _as_json(payload)
        if action in ("draft", "publish"):
            _verify_media(db, kind, payload)
        draft_doi = payload.get("doi") or None
        _check_doi(db, record_id, draft_doi)
        public_doi = (json.loads(published).get("doi") or None) if published else None
        values = (new_slug, revision, status, raw, published, draft_doi, public_doi,
                  first_at, public_at, public_revision, now, actor)
        if row is None:
            record_id = db.execute("""
                INSERT INTO records (kind,slug,revision,status,draft_json,public_json,draft_doi,
                    public_doi,first_published_at,public_updated_at,public_revision,updated_at,updated_by)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
            """, (kind, *values)).lastrowid
        else:
            db.execute("""
                UPDATE records SET slug=?,revision=?,status=?,draft_json=?,public_json=?,draft_doi=?,
                    public_doi=?,first_published_at=?,public_updated_at=?,public_revision=?,updated_at=?,
                    updated_by=? WHERE id=?
            """, (*values, record_id))
        db.execute("INSERT OR IGNORE INTO slug_names (kind,slug,record_id) VALUES (?,?,?)",
                   (kind, new_slug, record_id))
        db.execute("INSERT INTO versions (record_id,revision,action,data_json,actor,created_at) VALUES (?,?,?,?,?,?)",
                   (record_id, revision, action, raw, actor, now))
        return get_record(kind, new_slug)
