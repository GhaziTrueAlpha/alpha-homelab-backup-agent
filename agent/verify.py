import hashlib
import json
from pathlib import Path


class VerifyError(RuntimeError):
    pass


def _sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_snapshot(store, snapshot_id):
    target = Path(store) / "snapshots" / snapshot_id
    manifest_path = target / "checksums.json"
    if not manifest_path.exists():
        raise VerifyError(f"missing checksums.json in snapshot {snapshot_id}")
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        expected = data["files"]
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        raise VerifyError(f"invalid checksum manifest: {exc}") from exc
    mismatches, missing, checked = [], [], 0
    expected_paths = set()
    for entry in expected:
        rel = (Path(entry["source"]) / entry["path"]).as_posix()
        expected_paths.add(rel)
        path = target / rel
        if not path.is_file():
            missing.append(rel)
            continue
        checked += 1
        actual = _sha256(path)
        if actual != entry["sha256"]:
            mismatches.append({"path": rel, "expected": entry["sha256"], "actual": actual})
    extras = sorted(
        path.relative_to(target).as_posix()
        for path in target.rglob("*")
        if path.is_file() and path.name != "checksums.json" and path.relative_to(target).as_posix() not in expected_paths
    )
    ok = not missing and not mismatches and not extras
    return {"snapshot_id": snapshot_id, "ok": ok, "checked": checked, "missing": missing, "mismatches": mismatches, "extras": extras, "undo": []}
