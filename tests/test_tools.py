import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from agent.policy import PolicyError, is_excluded, validate_manifest
from agent.prune import PruneError, prune_snapshots
from agent.snapshot import SnapshotError, create_snapshot, new_snapshot_id
from agent.tools import ToolError, build_registry
from agent.verify import verify_snapshot


def make_workspace(root):
    root = Path(root)
    src = root / "src"
    (src / "docs").mkdir(parents=True)
    (src / "docs" / "plan.txt").write_text("launch plan", encoding="utf-8")
    (src / "cache.tmp").write_text("ignore", encoding="utf-8")
    (src / ".git").mkdir()
    (src / ".git" / "config").write_text("secret", encoding="utf-8")
    (src / "__pycache__").mkdir()
    (src / "__pycache__" / "x.pyc").write_text("bytecode", encoding="utf-8")
    store = root / "store"
    manifest = validate_manifest({"job": "test-job", "sources": [{"name": "files", "path": str(src)}], "store": str(store), "retention": 2})
    return manifest, src, store


class ToolTests(unittest.TestCase):
    def test_policy_rejects_unsafe_names_overlap_retention_and_root_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "src"
            src.mkdir()
            with self.assertRaises(PolicyError):
                validate_manifest({"sources": [{"name": "../bad", "path": str(src)}], "store": str(root / "store")})
            with self.assertRaises(PolicyError):
                validate_manifest({"sources": [{"name": "a", "path": str(src)}], "store": str(src / "backup")})
            with self.assertRaises(PolicyError):
                validate_manifest({"sources": [{"name": "a", "path": str(src)}], "store": str(root / "store"), "retention": 0})
            with self.assertRaises(PolicyError):
                validate_manifest({"sources": [{"name": "a", "path": str(src)}], "store": str(root / "elsewhere")}, allowed_root=str(root / "store"))

    def test_exclude_patterns_cover_dirs_suffixes_and_basename(self):
        patterns = [".git/**", "**/__pycache__/**", "*.tmp", "**/*.log"]
        self.assertTrue(is_excluded(".git/config", patterns))
        self.assertTrue(is_excluded("pkg/__pycache__/mod.pyc", patterns))
        self.assertTrue(is_excluded("cache.tmp", patterns))
        self.assertTrue(is_excluded("app.log", patterns))
        self.assertTrue(is_excluded("logs/app.log", patterns))
        self.assertFalse(is_excluded("docs/plan.txt", patterns))

    def test_snapshot_verify_tamper_missing_and_extra_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest, src, store = make_workspace(tmp)
            snap = create_snapshot(manifest, snapshot_id="snap-a")
            self.assertEqual(snap["snapshot_id"], "snap-a")
            self.assertEqual(snap["files"], 1)
            self.assertTrue(verify_snapshot(manifest["store"], "snap-a")["ok"])
            target = Path(snap["path"]) / "files" / "docs" / "plan.txt"
            target.write_text("tampered", encoding="utf-8")
            (Path(snap["path"]) / "files" / "extra.txt").write_text("extra", encoding="utf-8")
            report = verify_snapshot(manifest["store"], "snap-a")
            self.assertFalse(report["ok"])
            self.assertEqual(len(report["mismatches"]), 1)
            self.assertEqual(report["extras"], ["files/extra.txt"])
            target.unlink()
            self.assertIn("files/docs/plan.txt", verify_snapshot(manifest["store"], "snap-a")["missing"])

    def test_snapshot_rejects_duplicate_and_invalid_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest, src, store = make_workspace(tmp)
            create_snapshot(manifest, snapshot_id="snap-a")
            with self.assertRaises(SnapshotError):
                create_snapshot(manifest, snapshot_id="snap-a")
            with self.assertRaises(SnapshotError):
                create_snapshot(manifest, snapshot_id="../escape")
            fixed = datetime(2026, 1, 1, tzinfo=timezone.utc)
            self.assertEqual(new_snapshot_id(store, now=fixed), "20260101T000000Z")

    def test_prune_moves_expired_snapshots_and_registry_dispatches(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest, src, store = make_workspace(tmp)
            registry = build_registry()
            for sid in ("snap-1", "snap-2", "snap-3"):
                registry.call("snapshot", manifest=manifest, snapshot_id=sid)
            result = prune_snapshots(manifest["store"], keep=2)
            self.assertEqual(result["removed"], ["snap-1"])
            self.assertFalse((store / "snapshots" / "snap-1").exists())
            self.assertTrue((Path(result["trash"]) / "snap-1").exists())
            self.assertEqual(result["kept"], ["snap-2", "snap-3"])
            self.assertEqual(len(registry.describe()), 3)
            with self.assertRaises(ToolError):
                registry.call("nope")
            with self.assertRaises(PruneError):
                prune_snapshots(manifest["store"], keep=0)


if __name__ == "__main__":
    unittest.main()
