"""Create a consistent SQLite backup or restore one to a new database path."""

import os
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path


# The primary key and the fields used by each application table.
_REQUIRED_SCHEMA = {
    "accounts": (("username",), "username password_hash role auth_version failed_attempts locked_until"),
    "records": (
        ("id",),
        "id kind slug revision status draft_json public_json draft_doi public_doi "
        "first_published_at public_updated_at public_revision updated_at updated_by",
    ),
    "versions": (("id",), "id record_id revision action data_json actor created_at"),
    "slug_names": (("kind", "slug"), "kind slug record_id"),
    "assets": (
        ("id",),
        "id label alt decorative source permission width height byte_size content "
        "version created_at",
    ),
}


def _validate(snapshot):
    if snapshot.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
        raise ValueError("数据库完整性检查失败。")
    tables = {row[0] for row in snapshot.execute("SELECT name FROM sqlite_schema WHERE type = 'table'")}
    for table, (expected_key, columns) in _REQUIRED_SCHEMA.items():
        if table not in tables:
            raise ValueError(f"数据库不完整，缺少表 {table}。")
        info = snapshot.execute(f"PRAGMA table_info({table})").fetchall()
        missing = set(columns.split()) - {row[1] for row in info}
        if missing:
            raise ValueError(f"数据表 {table} 缺少字段 {', '.join(sorted(missing))}。")
        key = tuple(name for _, name in sorted((row[5], row[1]) for row in info if row[5]))
        if key != expected_key:
            raise ValueError(f"数据表 {table} 的主键与当前站点不兼容。")
    if snapshot.execute("PRAGMA foreign_key_check").fetchone() is not None:
        raise ValueError("数据库存在失效的外键引用。")


def _check_destination(destination):
    for suffix in ("", "-wal", "-shm", "-journal"):
        candidate = Path(str(destination) + suffix)
        if os.path.lexists(candidate):
            raise FileExistsError(f"目标文件已存在，请选择新路径：{candidate}")


def _copy_database(source, destination):
    source = Path(source).expanduser().resolve(strict=True)
    destination = Path(destination).expanduser().absolute()
    _check_destination(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    # The private staging directory and the destination share a filesystem.
    with tempfile.TemporaryDirectory(prefix=".lab-backup-", dir=destination.parent) as staging:
        staged = Path(staging) / "snapshot.sqlite3"
        staged.touch(mode=0o600)
        with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as live:
            with closing(sqlite3.connect(staged)) as snapshot:
                live.backup(snapshot, pages=256)
                snapshot.execute("PRAGMA trusted_schema=OFF")
                snapshot.execute("PRAGMA journal_mode=DELETE")
                _validate(snapshot)
        _check_destination(destination)
        # On Windows rename refuses an existing target. On POSIX link provides
        # the same atomic, no-overwrite publication of the verified snapshot.
        if os.name == "nt":
            os.rename(staged, destination)
        else:
            os.link(staged, destination)
    return destination


def backup(database, destination):
    """Capture committed records, account data, history and media to a new file."""
    return _copy_database(database, destination)


def restore(database, source):
    """Restore source to a new database path. Stop the site before switching files."""
    return _copy_database(source, database)
