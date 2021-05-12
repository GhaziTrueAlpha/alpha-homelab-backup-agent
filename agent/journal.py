import json
import shutil
from datetime import datetime, timezone
from pathlib import Path


class JournalError(RuntimeError):
    pass


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Journal:
    def __init__(self, store):
        self.store = Path(store).resolve()
        self.path = self.store / "journal.json"

    def load(self):
        if not self.path.exists():
            return {"version": 1, "entries": []}
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise JournalError(f"cannot read journal {self.path}: {exc}") from exc
        if not isinstance(data, dict) or not isinstance(data.get("entries"), list):
            raise JournalError("journal format is invalid")
        return data

    def _save(self, data):
        self.store.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")
        temp.replace(self.path)

    def append(self, tool, args, result, undo):
        data = self.load()
        data["entries"].append({"seq": len(data["entries"]) + 1, "at": utc_now(), "tool": tool, "args": args, "result": result, "undo": undo})
        self._save(data)

    def _safe(self, raw):
        path = Path(raw).resolve()
        if path != self.store and self.store not in path.parents:
            raise JournalError(f"undo path escapes store: {path}")
        return path

    def _apply(self, action, applied):
        op = action.get("op")
        if op == "rmtree":
            target = self._safe(action["path"])
            if target.exists():
                shutil.rmtree(target)
                applied.append({"op": "rmtree", "path": str(target)})
        elif op == "move":
            source = self._safe(action["from"])
            target = self._safe(action["to"])
            if not source.exists():
                raise JournalError(f"cannot restore missing path: {source}")
            if target.exists():
                raise JournalError(f"restore target already exists: {target}")
            target.parent.mkdir(parents=True, exist_ok=True)
            source.replace(target)
            applied.append({"op": "move", "from": str(source), "to": str(target)})
        elif op == "unlink":
            target = self._safe(action["path"])
            if target.exists():
                target.unlink()
                applied.append({"op": "unlink", "path": str(target)})
        else:
            raise JournalError(f"unsupported undo op: {op!r}")

    def rollback(self):
        data = self.load()
        entries = list(reversed(data["entries"]))
        applied = []
        for entry in entries:
            for action in reversed(entry.get("undo", [])):
                self._apply(action, applied)
        data["entries"] = []
        data["last_rollback"] = {"at": utc_now(), "undone_entries": len(entries)}
        self._save(data)
        return applied
