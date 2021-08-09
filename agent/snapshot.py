import hashlib
import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path

from .policy import is_excluded


class SnapshotError(RuntimeError):
    pass


def _sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def new_snapshot_id(store, now=None):
    stamp = (now or datetime.now(timezone.utc)).strftime("%Y%m%dT%H%M%SZ")
    candidate = stamp
    index = 2
    while (Path(store) / "snapshots" / candidate).exists():
        candidate = f"{stamp}-{index}"
        index += 1
    return candidate


def _copy_source(source, target, excludes):
    root = Path(source["path"])
    copied = []
    for current, dirs, files in os.walk(root, followlinks=False):
        current_path = Path(current)
        relative_dir = current_path.relative_to(root).as_posix()
        kept_dirs = []
        for name in sorted(dirs):
            rel = name if relative_dir == "." else f"{relative_dir}/{name}"
            child = current_path / name
            if child.is_symlink():
                raise SnapshotError(f"symlink directory refused: {child}")
            if not is_excluded(rel, excludes):
                kept_dirs.append(name)
        dirs[:] = kept_dirs
        for name in sorted(files):
            src = current_path / name
            rel = src.relative_to(root).as_posix()
            if is_excluded(rel, excludes):
                continue
            if src.is_symlink():
                raise SnapshotError(f"symlink file refused: {src}")
            dest = target / source["name"] / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
            copied.append({"source": source["name"], "path": rel, "sha256": _sha256(dest), "size": dest.stat().st_size})
    return copied


def create_snapshot(manifest, snapshot_id=None, now=None):
    store = Path(manifest["store"])
    snapshots = store / "snapshots"
    snapshots.mkdir(parents=True, exist_ok=True)
    snap_id = snapshot_id or new_snapshot_id(store, now=now)
    allowed_chars = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_")
    if not snap_id or any(ch not in allowed_chars for ch in snap_id):
        raise SnapshotError(f"invalid snapshot id: {snap_id!r}")
    target = snapshots / snap_id
    if target.exists():
        raise SnapshotError(f"snapshot already exists: {snap_id}")
    target.mkdir(parents=True)
    try:
        entries = []
        for source in manifest["sources"]:
            entries.extend(_copy_source(source, target, manifest["exclude"]))
        (target / "checksums.json").write_text(json.dumps({"snapshot_id": snap_id, "files": entries}, indent=2, sort_keys=True), encoding="utf-8")
    except Exception:
        shutil.rmtree(target, ignore_errors=True)
        raise
    return {
        "snapshot_id": snap_id,
        "path": str(target),
        "files": len(entries),
        "bytes": sum(entry["size"] for entry in entries),
        "undo": [{"op": "rmtree", "path": str(target)}],
    }
