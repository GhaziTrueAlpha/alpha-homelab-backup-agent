# Homelab Backup Agent with Rollback Journal

> Homelab operators want an agentic backup assistant that plans, executes, verifies, and can undo snapshot jobs without opaque shell scripts. This local CLI exposes snapshot, verify, and prune tools to a bounded planner, defaults to dry-run, records a reversible journal, and enforces retention and path policy with no external APIs. Every mutation can be rewound from the journal.

**Stack:** Agentic AI

**Status:** v0.4.0 development checkpoint (2020-05-24)

## Recent checkpoints
- v0.1.0 (2020-01-14): backup-agent: scaffold manifest-loading CLI that prints job summary
- v0.2.0 (2020-01-26): prepare backup-agent: add manifest validation, path confinement, and exclude matching policy...
- v0.3.0 (2020-05-18): backup-agent: add manifest validation, path confinement, and exclude matching policy
- v0.4.0 (2020-05-24): document backup-agent: add atomic journal append and confined undo application implementation notes in DEVLOG

## Next milestone
- v0.5.0: backup-agent: add atomic journal append and confined undo application
