# Homelab Backup Agent with Rollback Journal

Homelab operators want an agentic backup assistant that plans, executes, verifies, and can undo snapshot jobs without opaque shell scripts. This local CLI exposes snapshot, verify, and prune tools to a bounded planner, defaults to dry-run, records a reversible journal, and enforces retention and path policy with no external APIs. Every mutation can be rewound from the journal.

**Stack:** Agentic AI  
**Edition:** Public  
**Maintainer:** Alpha Insiders

## Features
- Bounded planner exposes describeable snapshot, verify, and prune tools with a dry-run plan and tool-event trace
- Checksummed snapshots with per-file SHA-256 manifest plus verification for missing, changed, and extra files
- Retention pruning moves expired snapshots to reversible trash rather than deleting them permanently
- Atomic rollback journal with path-containment checks, manifest policy validation, JSON trace mode, and unittest coverage

## Quick start
```bash
Create a manifest JSON with job, sources, store, retention, and optional exclude patterns, then run python backup_agent.py --manifest manifest.json for a dry-run plan. Add --execute to apply the plan and --rollback to undo all journaled actions. Use --allowed-root to confine the store and --json for newline-delimited events plus a summary line. Run python -m unittest discover -s tests.
```

## Project layout
- `CHANGELOG.md`
- `LICENSE`
- `README.md`
- `VERSION`
- `agent/__init__.py`
- `agent/journal.py`
- `agent/planner.py`
- `agent/policy.py`
- `agent/prune.py`
- `agent/snapshot.py`
- `agent/tools.py`
- `agent/verify.py`
- `backup_agent.py`
- `docs/DEVLOG.md`
- `tests/test_cli.py`
- `tests/test_planner_rollback.py`
- `tests/test_tools.py`

## Versioning
This repository follows a versioned commit timeline: each commit in the history records a concrete milestone, starting from 0.1.0 up to v1.0.0. See `CHANGELOG.md` for the full release timeline.

## License
MIT © 2026 Alpha Insiders
