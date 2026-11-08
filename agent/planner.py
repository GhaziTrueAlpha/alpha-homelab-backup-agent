from .journal import Journal
from .tools import build_registry


class PlannerError(RuntimeError):
    pass


class BackupPlanner:
    def __init__(self, manifest, dry_run=True, registry=None, journal=None, emit=None):
        self.manifest = manifest
        self.dry_run = dry_run
        self.registry = registry or build_registry()
        self.journal = journal or Journal(manifest["store"])
        self.emit = emit or (lambda event: None)
        self.trace = []

    def _record(self, tool, args, observation, planned=False):
        event = {"tool": tool, "args": args, "planned": planned, "observation": observation}
        self.trace.append(event)
        self.emit(event)

    def plan(self, snapshot_id=None):
        from .snapshot import new_snapshot_id
        sid = snapshot_id or new_snapshot_id(self.manifest["store"])
        return sid, [
            ("snapshot", {"manifest": self.manifest, "snapshot_id": sid}),
            ("verify", {"store": self.manifest["store"], "snapshot_id": sid}),
            ("prune", {"store": self.manifest["store"], "keep": self.manifest["retention"]}),
        ]

    def run(self, snapshot_id=None):
        sid, steps = self.plan(snapshot_id)
        for name, args in steps:
            if self.dry_run:
                self._record(name, args, {"planned": True}, planned=True)
                continue
            result = self.registry.call(name, **args)
            undo = result.pop("undo", [])
            if name == "verify" and not result.get("ok", False):
                self.journal.append(name, args, result, undo)
                self._record(name, args, result)
                raise PlannerError(f"verification failed for snapshot {sid}")
            if name == "prune" and not result.get("removed"):
                self._record(name, args, result)
                continue
            self.journal.append(name, args, result, undo)
            self._record(name, args, result)
        return {"snapshot_id": sid, "dry_run": self.dry_run, "trace": self.trace}
