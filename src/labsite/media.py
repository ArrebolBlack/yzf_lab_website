"""Store optimized images and authorize their public use from live content snapshots."""

from collections import defaultdict
from io import BytesIO
import json
from uuid import uuid4

from flask import Blueprint, Response, abort, flash, redirect, render_template, request, session, url_for
from PIL import Image, ImageOps

from .store import get_db


bp = Blueprint("media", __name__)

STOCK = (
    ("pku-campus", "北京大学 · 西门", "北京大学西门的校名匾额与彩绘檐梁。"),
    ("hero", "首页 · 山脊点云", "青白色扫描点描绘相邻山峰与前景坡面。"),
    ("perception", "感知 · 环面点云", "青绿色点云构成带有褶皱的三维环面。"),
    ("learning", "学习 · 流形轨迹", "三组蓝白轨迹沿折叠曲面交错展开。"),
    ("systems", "系统 · 网络拓扑", "三层橄榄色网格通过稀疏的纵向连线连接。"),
    ("spike-camera", "神经形态脉冲相机", "红黑色脉冲相机，机身左侧装有镜头。"),
    ("recvidar-car-sequence", "recVidarReal2019 高速车辆序列",
     "同一辆汽车驶过固定相机时的三帧灰度重建图，依次可见车头、前车门和后车门"),
    ("recvidar-car-poster", "recVidarReal2019 高速车辆视频封面", "固定脉冲相机记录的车辆重建画面。"),
    ("wisa-ssim-zh", "WISA 重建结果 · 中文", "同一卷积解码器加入 WISA 后，蝾螈影片的平均 SSIM 从 0.532 升至 0.729，老虎影片从 0.232 升至 0.546。"),
    ("wisa-ssim-en", "WISA 重建结果 · 英文", "Adding WISA to the CNN decoder raised mean SSIM from 0.532 to 0.729 for the salamander clip and from 0.232 to 0.546 for the tiger clip."),
)
STOCK_ITEMS = [
    {"path": f"/static/imagery/{name}.webp", "label": label, "alt": alt}
    for name, label, alt in STOCK
]
STOCK_ALT = {item["path"]: item["alt"] for item in STOCK_ITEMS}
UPLOAD_LIMIT = 8 * 1024 * 1024
PIXEL_LIMIT = 16_000_000
MAX_EDGE = 1920
FORMATS = ("JPEG", "PNG", "WEBP")

# Only dedicated image fields grant access to an uploaded asset.
IMAGE_FIELDS = {
    "site": ("hero_image", "team_photo_url"),
    "research": ("image", "image_url"),
    "people": ("image", "portrait_url"),
    "publications": ("image", "image_url", "result_image"),
    "news": ("image", "image_url"),
    "work": ("image", "image_url"),
    "projects": ("image", "image_url", "sample_image", "sample_poster"),
    "courses": ("cover_url",),
}
IMAGE_LIST_FIELDS = {
    "site": (("contact_photos", "url"), ("funders", "image")),
    "work": (("figures", "url"),),
}


def image_references(kind, data):
    """Yield the editor field name and path of each default or English image."""
    for prefix, fields in (("", data), ("en_", data.get("i18n", {}).get("en", {}))):
        for field in IMAGE_FIELDS.get(kind, ()):
            path = fields.get(field)
            if isinstance(path, str) and path:
                yield prefix + field, path
        for field, url_key in IMAGE_LIST_FIELDS.get(kind, ()):
            for item in fields.get(field, []):
                path = item.get(url_key)
                if isinstance(path, str) and path:
                    yield prefix + field, path


def image_paths(kind, data):
    """Count an image once per snapshot, even when both languages use it."""
    return {path for _, path in image_references(kind, data)}


def _stored_paths(kind, document):
    return json.dumps(sorted(image_paths(kind, json.loads(document)))) if document else "[]"


def _media_db():
    db = get_db()
    db.create_function("lab_image_paths", 2, _stored_paths, deterministic=True)
    return db


REFERENCES = """
WITH snapshots AS (
    SELECT kind, slug, CASE WHEN status = 'trash' THEN 'trash' ELSE 'draft' END AS state,
           0 AS revision, draft_json AS doc FROM records
    UNION ALL
    SELECT kind, slug, 'public', 0, public_json FROM records WHERE status = 'published'
    UNION ALL
    SELECT r.kind, r.slug, 'history', v.revision, v.data_json
    FROM versions v JOIN records r ON r.id = v.record_id
), images AS (
    SELECT kind, slug, state, revision, image.value AS path,
           coalesce(nullif(json_extract(doc, '$.name'), ''), nullif(json_extract(doc, '$.title'), ''), slug) AS title
    FROM snapshots, json_each(lab_image_paths(kind, doc)) AS image
)
"""


def init_db():
    get_db().execute("""
        CREATE TABLE IF NOT EXISTS assets (
            id TEXT PRIMARY KEY NOT NULL,
            label TEXT NOT NULL,
            alt TEXT NOT NULL,
            decorative INTEGER NOT NULL CHECK (decorative IN (0, 1)),
            source TEXT NOT NULL,
            permission TEXT NOT NULL,
            width INTEGER NOT NULL,
            height INTEGER NOT NULL,
            byte_size INTEGER NOT NULL,
            content BLOB NOT NULL,
            version INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
        )
    """)


def media_choices():
    rows = get_db().execute("""
        SELECT '/media/' || id AS path, label, alt FROM assets
        ORDER BY created_at DESC, rowid DESC
    """)
    return [dict(row) for row in rows] + [item.copy() for item in STOCK_ITEMS]


def image_alt(value, fallback=""):
    if not isinstance(value, str) or not value.startswith("/media/"):
        return STOCK_ALT.get(value, fallback) if isinstance(value, str) else fallback
    row = get_db().execute("SELECT alt FROM assets WHERE id=?", (value[7:],)).fetchone()
    return row["alt"] if row else fallback


class MediaInputError(ValueError):
    """Feedback for a correctable edit or upload."""


class MediaConflict(MediaInputError):
    """A concurrently edited or referenced asset must be reviewed."""


def _metadata():
    fields = (
        ("label", "名称或用途", 160),
        ("alt", "替代文本", 500),
        ("source", "图片来源", 1000),
        ("permission", "公开许可", 1000),
    )
    decorative = request.form.get("decorative") in ("1", "on", "true")
    values = {"decorative": int(decorative)}
    for key, name, limit in fields:
        text = request.form.get(key, "").strip()
        if key == "alt" and decorative:
            text = ""
        elif not text:
            raise MediaInputError(f"请填写{name}。" if key != "alt" else "请填写替代文本，或勾选纯装饰图片。")
        if len(text) > limit:
            raise MediaInputError(f"{name}最多可填 {limit} 个字符。")
        values[key] = text
    return values


def _image():
    file = request.files.get("file")
    if not file or not file.filename:
        raise MediaInputError("请选择要上传的图片。")
    raw = file.stream.read(UPLOAD_LIMIT + 1)
    if len(raw) > UPLOAD_LIMIT:
        raise MediaInputError("图片超过 8 MiB，请压缩后再上传。")
    try:
        with Image.open(BytesIO(raw), formats=FORMATS) as probe:
            if probe.width * probe.height > PIXEL_LIMIT:
                raise MediaInputError("图片超过 1600 万像素，请缩小尺寸后再上传。")
            if getattr(probe, "n_frames", 1) != 1:
                raise MediaInputError("请选择单帧图片。")
            probe.verify()
        with Image.open(BytesIO(raw), formats=FORMATS) as original:
            # Discard EXIF, comments, profiles and original bytes after orientation.
            oriented = ImageOps.exif_transpose(original)
            oriented.thumbnail((MAX_EDGE, MAX_EDGE), Image.Resampling.LANCZOS)
            alpha = "A" in oriented.getbands() or "transparency" in oriented.info
            pixels = oriented.convert("RGBA" if alpha else "RGB")
            pixels.info.clear()
            output = BytesIO()
            pixels.save(output, "WEBP", quality=83, method=4)
            content = output.getvalue()
            return {"content": content, "width": pixels.width, "height": pixels.height, "byte_size": len(content)}
    except MediaInputError:
        raise
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as error:
        raise MediaInputError("无法读取图片，请选择完整的单帧 JPEG、PNG 或 WebP 文件。") from error


def _library(location=None):
    refs = defaultdict(list)
    for row in _media_db().execute(REFERENCES + """
        SELECT path, kind, slug, state, title, MAX(revision) AS latest, COUNT(*) AS count
        FROM images WHERE path LIKE '/media/%' OR path LIKE '/static/imagery/%'
        GROUP BY path, kind, slug, state
        ORDER BY kind, slug, CASE state WHEN 'public' THEN 0 WHEN 'history' THEN 2 ELSE 1 END
    """):
        ref = dict(row)
        if ref["state"] == "history":
            ref["state"] = f"历史版本（{ref['count']} 个，最近为 v{ref['latest']}）"
        refs[row["path"]].append(ref)
    items = []
    for row in get_db().execute("""
        SELECT id, '/media/' || id AS path, label, alt, decorative, source, permission,
               width, height, byte_size AS bytes, version FROM assets
        ORDER BY created_at DESC, rowid DESC
    """):
        item = dict(row)
        item["references"] = refs[item["path"]]
        items.append(item)
    stock = [{**item, "references": refs[item["path"]]} for item in STOCK_ITEMS]
    return render_template("media.html", media_items=items, stock_items=stock,
                           form_values=request.form, form_location=location)


@bp.get("/admin/media/")
def index():
    return _library()


def _success(message):
    flash(message, "success")
    return redirect(url_for("media.index"), code=303)


def _error(error, location=None):
    flash(str(error), "error")
    return _library(location), 409 if isinstance(error, MediaConflict) else 422


@bp.post("/admin/media/upload")
def upload():
    try:
        values = _metadata() | _image() | {"id": str(uuid4())}
    except MediaInputError as error:
        return _error(error, "upload")
    get_db().execute("""
        INSERT INTO assets (id, label, alt, decorative, source, permission, width, height, byte_size, content)
        VALUES (:id, :label, :alt, :decorative, :source, :permission, :width, :height, :byte_size, :content)
    """, values)
    return _success("图片已上传，可以在内容编辑页选择。")


def _update(asset_id, statement, values):
    version = request.form.get("version", type=int)
    if version is None or not 0 < version < 2**63:
        raise MediaConflict("图片版本无效，请刷新页面后重试。")
    db = get_db()
    cursor = db.execute(statement, {**values, "id": str(asset_id), "version": version})
    if not cursor.rowcount:
        if not db.execute("SELECT 1 FROM assets WHERE id=?", (str(asset_id),)).fetchone():
            abort(404)
        raise MediaConflict("图片已发生变化。请核对媒体库中的最新版本后再提交。")


@bp.post("/admin/media/<uuid:asset_id>/edit")
def edit(asset_id):
    try:
        _update(asset_id, """
            UPDATE assets SET label=:label, alt=:alt, decorative=:decorative,
                source=:source, permission=:permission, version=version+1
            WHERE id=:id AND version=:version
        """, _metadata())
    except MediaInputError as error:
        return _error(error, str(asset_id))
    return _success("图片信息已保存。")


@bp.post("/admin/media/<uuid:asset_id>/replace")
def replace(asset_id):
    try:
        _update(asset_id, """
            UPDATE assets SET content=:content, width=:width, height=:height,
                byte_size=:byte_size, version=version+1
            WHERE id=:id AND version=:version
        """, _image())
    except MediaInputError as error:
        return _error(error, f"replace-{asset_id}")
    return _success("图片已替换，所有引用位置保留原地址。")


@bp.post("/admin/media/<uuid:asset_id>/delete")
def delete(asset_id):
    db = _media_db()
    try:
        # Serialize against the content store's edits, including new draft references.
        with db:
            db.execute("BEGIN IMMEDIATE")
            path = f"/media/{asset_id}"
            if db.execute(REFERENCES + "SELECT 1 FROM images WHERE path=? LIMIT 1", (path,)).fetchone():
                raise MediaConflict("这张图片仍被内容或历史版本引用。请查看引用位置，可用“替换图片文件”更新图片。")
            _update(asset_id, "DELETE FROM assets WHERE id=:id AND version=:version", {})
    except MediaInputError as error:
        return _error(error)
    return _success("未被引用的图片已删除。")


@bp.get("/media/<uuid:asset_id>")
def serve(asset_id):
    sql = "SELECT content FROM assets WHERE id=:id"
    if not session.get("user"):
        sql += """ AND EXISTS (
            SELECT 1 FROM records, json_each(lab_image_paths(kind, public_json)) AS image
             WHERE status = 'published' AND instr(public_json, :id) > 0
               AND image.value = '/media/' || :id
        )"""
    row = _media_db().execute(sql, {"id": str(asset_id)}).fetchone()
    response = Response(row["content"], mimetype="image/webp") if row else Response(status=404)
    response.headers["Cache-Control"] = "private, no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.vary.add("Cookie")
    return response
