import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from agent.journal import Journal, JournalError
from agent.planner import BackupPlanner, PlannerError
from agent.policy import validate_manifest
from agent.tools import ToolRegistry, build_registry


def scenario(root):
    root = Path(root)
    src = root / "src"
    (src / "sub").mkdir(parents=True)
    (src / "a.txt").write_text("alpha", encoding="utf-8")
    (src / "sub" / "b.txt").write_text("beta", encoding="utf-8")
    store = root / "store"
    manifest = validate_manifest({"job": "nightly", "sources": [{"name": "data", "path": str(src)}], "store": str(store), "retention": 1})
    return manifest, src, store


class PlannerRollbackTests(unittest.TestCase):
    def test_dry_run_plans_three_tools_without_touching_disk(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest, src, store = scenario(tmp)
            events = []
            result = BackupPlanner(manifest, dry_run=True, emit=events.append).run(snapshot_id="plan-1")
            self.assertTrue(result["dry_run"])
            self.assertEqual([event["tool"] for event in result["trace"]], ["snapshot", "verify", "prune"])
            self.assertTrue(all(event["planned"] for event in events))
            self.assertFalse(store.exists())
            self.assertEqual((src / "a.txt").read_text(encoding="utf-8"), "alpha")

    def test_execute_prune_and_rollback_restore_original_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest, src, store = scenario(tmp)
            registry = build_registry()
            journal = Journal(manifest["store"])
            first = BackupPlanner(manifest, dry_run=False, registry=registry, journal=journal).run(snapshot_id="20260101T000000Z")
            self.assertEqual(first["snapshot_id"], "20260101T000000Z")
            BackupPlanner(manifest, dry_run=False, registry=registry, journal=journal).run(snapshot_id="20260102T000000Z")
            self.assertFalse((store / "snapshots" / "20260101T000000Z").exists())
            self.assertTrue((store / "snapshots" / "20260102T000000Z").exists())
            self.assertEqual([entry["tool"] for entry in journal.load()["entries"]], ["snapshot", "verify", "snapshot", "verify", "prune"])
            applied = journal.rollback()
            self.assertEqual([item["op"] for item in applied], ["move", "rmtree", "rmtree"])
            self.assertFalse((store / "snapshots" / "20260101T000000Z").exists())
            self.assertFalse((store / "snapshots" / "20260102T000000Z").exists())
            self.assertEqual(journal.load()["entries"], [])
            self.assertEqual(journal.rollback(), [])

    def test_verify_failure_aborts_before_prune_and_can_be_rolled_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest, src, store = scenario(tmp)
            base = build_registry()
            calls = []
            registry = ToolRegistry()

            def snapshot_tool(**kwargs):
                calls.append("snapshot")
                return base.call("snapshot", **kwargs)

            def verify_tool(**kwargs):
                calls.append("verify")
                return {"snapshot_id": kwargs["snapshot_id"], "ok": False, "missing": ["data/x"], "mismatches": [], "extras": [], "undo": []}

            def prune_tool(**kwargs):
                calls.append("prune")
                return base.call("prune", **kwargs)

            registry.register("snapshot", "snapshot", {}, snapshot_tool)
            registry.register("verify", "verify", {}, verify_tool)
            registry.register("prune", "prune", {}, prune_tool)
            journal = Journal(manifest["store"])
            with self.assertRaises(PlannerError):
                BackupPlanner(manifest, dry_run=False, registry=registry, journal=journal).run(snapshot_id="fail-1")
            self.assertEqual(calls, ["snapshot", "verify"])
            self.assertTrue((store / "snapshots" / "fail-1").exists())
            undo = journal.rollback()
            self.assertEqual([item["op"] for item in undo], ["rmtree"])
            self.assertFalse((store / "snapshots" / "fail-1").exists())

    def test_journal_rejects_undo_path_escaping_store(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / "store"
            store.mkdir()
            journal = Journal(str(store))
            journal.append("fake", {}, {}, [{"op": "rmtree", "path": str(Path(tmp) / "outside")}])
            with self.assertRaises(JournalError):
                journal.rollback()


if __name__ == "__main__":
    unittest.main()
