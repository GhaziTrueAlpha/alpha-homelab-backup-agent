import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def write_case(root):
    root = Path(root)
    src = root / "src"
    src.mkdir()
    (src / "note.txt").write_text("hello", encoding="utf-8")
    store = root / "store"
    manifest = root / "manifest.json"
    manifest.write_text(json.dumps({"job": "cli-job", "sources": [{"name": "notes", "path": str(src)}], "store": str(store), "retention": 1}), encoding="utf-8")
    return manifest, src, store


def run_cli(*args):
    return subprocess.run([sys.executable, str(ROOT / "backup_agent.py"), *args], capture_output=True, text=True, cwd=ROOT)


class CliTests(unittest.TestCase):
    def test_dry_run_execute_rollback_flow_with_json_trace(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest, src, store = write_case(tmp)
            dry = run_cli("--manifest", str(manifest), "--json")
            self.assertEqual(dry.returncode, 0, dry.stderr)
            lines = [json.loads(line) for line in dry.stdout.strip().splitlines() if line.strip()]
            self.assertEqual([line["tool"] for line in lines[:-1]], ["snapshot", "verify", "prune"])
            self.assertEqual(lines[-1]["summary"]["dry_run"], True)
            self.assertEqual(lines[-1]["summary"]["events"], 3)
            self.assertFalse(store.exists())
            executed = run_cli("--manifest", str(manifest), "--execute", "--snapshot-id", "cli-1")
            self.assertEqual(executed.returncode, 0, executed.stderr)
            self.assertIn("[CALL] snapshot", executed.stdout)
            self.assertTrue((store / "snapshots" / "cli-1" / "notes" / "note.txt").exists())
            rolled = run_cli("--manifest", str(manifest), "--rollback")
            self.assertEqual(rolled.returncode, 0, rolled.stderr)
            payload = json.loads(rolled.stdout)
            self.assertTrue(payload["rolled_back"])
            self.assertFalse((store / "snapshots" / "cli-1").exists())

    def test_rollback_works_after_source_directory_is_removed(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest, src, store = write_case(tmp)
            self.assertEqual(run_cli("--manifest", str(manifest), "--execute", "--snapshot-id", "gone-1").returncode, 0)
            shutil.rmtree(src)
            rolled = run_cli("--manifest", str(manifest), "--rollback")
            self.assertEqual(rolled.returncode, 0, rolled.stderr)
            self.assertFalse((store / "snapshots" / "gone-1").exists())

    def test_invalid_manifest_conflicting_flags_and_missing_store(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest, src, store = write_case(tmp)
            bad = Path(tmp) / "bad.json"
            bad.write_text(json.dumps({"sources": [{"name": "../bad", "path": str(src)}], "store": str(store)}), encoding="utf-8")
            proc = run_cli("--manifest", str(bad))
            self.assertEqual(proc.returncode, 2)
            self.assertIn("unsafe source name", proc.stderr)
            conflict = run_cli("--manifest", str(manifest), "--execute", "--rollback")
            self.assertEqual(conflict.returncode, 2)
            missing = run_cli("--manifest", str(manifest), "--rollback")
            self.assertEqual(missing.returncode, 1)
            self.assertIn("backup store does not exist", missing.stderr)


if __name__ == "__main__":
    unittest.main()
