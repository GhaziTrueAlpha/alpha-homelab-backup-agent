import shutil
from datetime import datetime, timezone
from pathlib import Path


class PruneError(RuntimeError):
    pass


def prune_snapshots(store, keep, now=None):
    if isinstance(keep, bool) or not isinstance(keep, int) or keep < 1:
        raise PruneError("retention keep must be an integer >= 1")
    snapshots = Path(store) / "snapshots"
    if not snapshots.exists():
        return {"removed": [], "kept": [], "trash": None, "undo": []}
    candidates = sorted(path for path in snapshots.iterdir() if path.is_dir() and not path.name.startswith("."))
    if len(candidates) <= keep:
        return {"removed": [], "kept": [path.name for path in candidates], "trash": None, "undo": []}
    expired = candidates[:-keep]
    stamp = (now or datetime.now(timezone.utc)).strftime("%Y%m%dT%H%M%S%fZ")
    trash = Path(store) / ".trash" / stamp
    trash.mkdir(parents=True, exist_ok=False)
    removed, undo = [], []
    try:
        for source in expired:
            destination = trash / source.name
            shutil.move(str(source), str(destination))
            removed.append(source.name)
            undo.append({"op": "move", "from": str(destination), "to": str(source)})
    except Exception:
        for action in reversed(undo):
            source = Path(action["from"])
            target = Path(action["to"])
            if source.exists() and not target.exists():
                shutil.move(str(source), str(target))
        shutil.rmtree(trash, ignore_errors=True)
        raise
    kept = [path.name for path in candidates if path.name not in set(removed)]
    return {"removed": removed, "kept": kept, "trash": str(trash), "undo": undo}
