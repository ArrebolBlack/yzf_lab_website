"""Serve verified raster images from a local copy of the original lab site."""

from functools import lru_cache
from pathlib import Path, PureWindowsPath
from stat import S_ISREG
from struct import error as StructError
from urllib.parse import quote, unquote, urlsplit

from flask import Blueprint, abort, current_app, has_app_context, has_request_context, request, send_file
from PIL import Image

from .schema import safe_image_url


bp = Blueprint("legacy_media", __name__)
SOURCE = "https://brain-inspired-lab.github.io/images/"
MIME_TYPES = {"PNG": "image/png", "JPEG": "image/jpeg", "GIF": "image/gif", "WEBP": "image/webp"}
SUFFIXES = {"", ".png", ".jpg", ".jpeg", ".gif", ".webp"}


@lru_cache(maxsize=512)
def _image_mime(path, size, mtime_ns, ctime_ns, inode):
    # File metadata is part of the key so a repaired or replaced mirror is rechecked.
    try:
        with Image.open(path, formats=list(MIME_TYPES)) as probe:
            mime = MIME_TYPES[probe.format]
            probe.verify()
            return mime
    except (OSError, EOFError, ValueError, SyntaxError, StructError, Image.DecompressionBombError):
        return None


def _local_file(filename):
    directory = current_app.config.get("LEGACY_MEDIA_DIR")
    if not directory or not filename:
        return None
    parts = filename.split("/")
    if any(not part or part.startswith(".") or part.endswith((" ", "."))
           or PureWindowsPath(part).is_reserved() for part in parts):
        return None
    if any(ch in '\\:<>"|?*' or ord(ch) < 32 or ord(ch) == 127 for ch in filename):
        return None
    if Path(parts[-1]).suffix.lower() not in SUFFIXES:
        return None
    try:
        mirror = Path(directory).resolve(strict=True)
        images = (mirror / "images").resolve(strict=True)
        path = images.joinpath(*parts).resolve(strict=True)
        if images != mirror / "images" or not path.is_relative_to(images):
            return None
        meta = path.stat()
        if not S_ISREG(meta.st_mode):
            return None
        mime = _image_mime(path, meta.st_size, meta.st_mtime_ns, meta.st_ctime_ns, meta.st_ino)
    except (OSError, RuntimeError, ValueError):
        return None
    return (path, mime) if mime else None


def local_image_url(url):
    """Prefer a verified mirror image and retain the source URL when unavailable."""
    if not has_app_context() or not isinstance(url, str) or not url.startswith(SOURCE):
        return url
    try:
        filename = unquote(urlsplit(url).path[len("/images/"):], errors="strict")
    except (UnicodeError, ValueError):
        return url
    if not _local_file(filename):
        return url
    mount = request.script_root if has_request_context() else ""
    return mount + "/images/" + quote(filename, safe="/")


def asset_url(value):
    """Validate the template image URL before applying the original site's mirror."""
    if isinstance(value, str) and value.startswith(SOURCE):
        value = value.replace(" ", "%20")
    return local_image_url(safe_image_url(value))


@bp.get("/images/<path:filename>")
def image(filename):
    item = _local_file(filename)
    if item is None:
        abort(404)
    path, mime = item
    response = send_file(path, mimetype=mime, conditional=True)
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response
