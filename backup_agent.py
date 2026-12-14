#!/usr/bin/env python3
"""Bounded homelab backup agent with dry-run planning and rollback journal."""
import argparse
import json
import sys
from pathlib import Path

from agent.journal import Journal, JournalError
from agent.planner import BackupPlanner, PlannerError
from agent.policy import PolicyError, validate_manifest
from agent.prune import PruneError
from agent.snapshot import SnapshotError
from agent.tools import ToolError
from agent.verify import VerifyError


def load_manifest(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read manifest {path}: {exc}") from exc


def make_emitter(as_json):
    def emit(event):
        if as_json:
            print(json.dumps(event, sort_keys=True))
            return
        status = "PLAN" if event["planned"] else "CALL"
        print(f"[{status}] {event['tool']}: {json.dumps(event['observation'], sort_keys=True)}")
    return emit


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--execute", action="store_true", help="apply the plan; default is dry-run")
    parser.add_argument("--rollback", action="store_true", help="undo every journaled action for the manifest store")
    parser.add_argument("--allowed-root", help="optional root confining the backup store")
    parser.add_argument("--snapshot-id", help="explicit snapshot id for execute mode")
    parser.add_argument("--json", action="store_true", help="emit newline-delimited JSON events plus a final summary")
    args = parser.parse_args(argv)
    if args.execute and args.rollback:
        parser.error("--execute and --rollback cannot be combined")
    try:
        manifest = validate_manifest(load_manifest(args.manifest), allowed_root=args.allowed_root, require_sources=not args.rollback)
    except (PolicyError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.rollback and not Path(manifest["store"]).exists():
        print(f"error: backup store does not exist: {manifest['store']}", file=sys.stderr)
        return 1
    try:
        if args.rollback:
            applied = Journal(manifest["store"]).rollback()
            print(json.dumps({"rolled_back": applied}, indent=2, sort_keys=True))
            return 0
        planner = BackupPlanner(manifest, dry_run=not args.execute, emit=make_emitter(args.json))
        result = planner.run(snapshot_id=args.snapshot_id)
        if args.json:
            print(json.dumps({"summary": {"snapshot_id": result["snapshot_id"], "dry_run": result["dry_run"], "events": len(result["trace"])}}, sort_keys=True))
        else:
            mode = "dry-run" if result["dry_run"] else "executed"
            print(f"{mode}: snapshot {result['snapshot_id']} ({len(result['trace'])} tool events)")
        return 0
    except (SnapshotError, VerifyError, PruneError, ToolError, JournalError, PlannerError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
