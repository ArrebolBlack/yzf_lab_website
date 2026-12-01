"""List, download or verify the images used by the bundled legacy snapshot."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
from http.client import IncompleteRead
import json
import os
from pathlib import Path, PurePosixPath
import sys
import tempfile
import time
from urllib.parse import quote, unquote, urlsplit
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
LOCK = Path(__file__).with_name("legacy-media-lock.json")
ORIGIN = "brain-inspired-lab.github.io"
REPOSITORY = "brain-inspired-lab/brain-inspired-lab.github.io"
REVISION = "d1fc3b59a948fcd3c33b9af2a3f04b86b97447d6"
RAW = f"https://raw.githubusercontent.com/{REPOSITORY}/{REVISION}/"
CHUNK = 256 * 1024


def strings(value):
    if isinstance(value, dict):
        for item in value.values():
            yield from strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif isinstance(value, str):
        yield value


def references():
    """Include gallery links and extensionless image paths in both languages."""
    found = {}
    for filename in sorted((ROOT / "content" / "legacy").glob("*.json")):
        for value in strings(json.loads(filename.read_text(encoding="utf-8"))):
            if not value.startswith(("http://", "https://", "/images/")):
                continue
            url = urlsplit(value)
            if url.hostname not in (None, ORIGIN) or not url.path.startswith("/images/"):
                continue
            path = unquote(url.path[1:], errors="strict")
            found.setdefault(path, set()).add(filename.stem)
    return found


def blob_digest(size):
    # Git object IDs cover the object header as well as the unmodified file.
    return hashlib.sha1(f"blob {size}\0".encode("ascii"), usedforsecurity=False)


def matches(path, spec):
    if not path.is_file() or path.stat().st_size != spec["size"]:
        return False
    digest = blob_digest(spec["size"])
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(CHUNK), b""):
            digest.update(chunk)
    return digest.hexdigest() == spec["oid"]


def download(path, target, spec):
    request = Request(RAW + quote(path, safe="/"), headers={"User-Agent": "BIL-legacy-media/1.0"})
    size = spec["size"]
    for attempt in range(3):
        partial = None
        try:
            with urlopen(request, timeout=60) as source, tempfile.NamedTemporaryFile(
                dir=target.parent, prefix=".mirror-", suffix=".part", delete=False
            ) as output:
                partial = Path(output.name)
                digest = blob_digest(size)
                total = 0
                for chunk in iter(lambda: source.read(CHUNK), b""):
                    total += len(chunk)
                    if total > size:
                        raise OSError("remote body exceeds the pinned size")
                    digest.update(chunk)
                    output.write(chunk)
            if total != size or digest.hexdigest() != spec["oid"]:
                raise OSError("remote body does not match the pinned Git blob")
            os.replace(partial, target)
            return
        except (OSError, IncompleteRead):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)
        finally:
            if partial is not None:
                partial.unlink(missing_ok=True)


def prepare(root, path, spec, verify):
    relative = PurePosixPath(path)
    if relative.is_absolute() or ".." in relative.parts or "\\" in path or ":" in path:
        raise ValueError("invalid mirror path")
    target = root.joinpath(*relative.parts)
    if not target.resolve().is_relative_to(root):
        raise ValueError("path resolves outside the mirror directory")
    if matches(target, spec):
        return "verified"
    if verify:
        raise ValueError("missing or incorrect size/hash")
    target.parent.mkdir(parents=True, exist_ok=True)
    download(path, target, spec)
    return "downloaded"


def main():
    instance = Path(os.environ.get("YZF_INSTANCE_DIR", ROOT / "instance" / "brain-inspired"))
    parser = argparse.ArgumentParser(description=__doc__)
    default_root = Path(os.environ.get("YZF_LEGACY_MEDIA_DIR", instance / "legacy-media"))
    parser.add_argument("--dest", type=Path, default=default_root,
                        help="mirror root containing images/ (default: selected instance/legacy-media)")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--list", action="store_true", help="list snapshot references, sizes and Git IDs offline")
    action.add_argument("--verify", action="store_true", help="check existing mirror offline, without writes")
    parser.add_argument("--workers", type=int, choices=range(1, 17), default=6)
    args = parser.parse_args()

    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    used = references()
    changed = set(used) ^ (set(lock) - {"LICENSE"})
    if changed:
        parser.exit(1, "Snapshot and pinned image list disagree:\n" + "\n".join(sorted(changed)) + "\n")
    total = sum(lock[path]["size"] for path in used)
    print(f"{len(used)} images, {total:,} bytes, plus upstream LICENSE. Commit {REVISION}.")
    if args.list:
        for path, spec in lock.items():
            sections = ", ".join(sorted(used.get(path, {"upstream license"})))
            print(f"{spec['size']:>9}  {spec['oid']}  {quote(path, safe='/')}  [{sections}]")
        return 0

    root = args.dest.resolve()
    counts = {"verified": 0, "downloaded": 0}
    errors = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        jobs = {pool.submit(prepare, root, path, spec, args.verify): path for path, spec in lock.items()}
        for job in as_completed(jobs):
            try:
                counts[job.result()] += 1
            except (OSError, ValueError, IncompleteRead) as error:
                errors.append((jobs[job], error))
    for path, error in sorted(errors):
        print(f"{quote(path, safe='/')}: {error}", file=sys.stderr)
    print(f"{root}: {counts['verified']} verified, {counts['downloaded']} downloaded, {len(errors)} errors.")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
