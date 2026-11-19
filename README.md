# Homelab Backup Agent with Rollback Journal

> Homelab operators want an agentic backup assistant that plans, executes, verifies, and can undo snapshot jobs without opaque shell scripts. This local CLI exposes snapshot, verify, and prune tools to a bounded planner, defaults to dry-run, records a reversible journal, and enforces retention and path policy with no external APIs. Every mutation can be rewound from the journal.

**Stack:** Agentic AI

**Status:** v0.19.0 development checkpoint (2026-11-19)

## Recent checkpoints
- v0.14.0 (2024-03-28): polish backup-agent: add bounded planner loop with dry-run events and journaled tool calls implementation...
- v0.15.0 (2026-05-23): backup-agent: add bounded planner loop with dry-run events and journaled tool calls
- v0.16.0 (2026-09-06): backup-agent: wire dry-run, execute, and rollback modes into the CLI
- v0.17.0 (2026-10-26): backup-agent: add tool-level tests for policy, snapshots, verify, and prune
- v0.18.0 (2026-11-08): backup-agent: abort planning on failed verification and test rollback semantics
- v0.19.0 (2026-11-19): refine backup-agent: finalize rollback without sources, JSON summary, and CLI flow tests implementation...

## Next milestone
- v1.0.0: backup-agent: finalize rollback without sources, JSON summary, and CLI flow tests
