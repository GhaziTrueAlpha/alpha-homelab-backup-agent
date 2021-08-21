# Homelab Backup Agent with Rollback Journal

> Homelab operators want an agentic backup assistant that plans, executes, verifies, and can undo snapshot jobs without opaque shell scripts. This local CLI exposes snapshot, verify, and prune tools to a bounded planner, defaults to dry-run, records a reversible journal, and enforces retention and path policy with no external APIs. Every mutation can be rewound from the journal.

**Stack:** Agentic AI

**Status:** v0.8.0 development checkpoint (2021-08-21)

## Recent checkpoints
- v0.3.0 (2020-05-18): backup-agent: add manifest validation, path confinement, and exclude matching policy
- v0.4.0 (2020-05-24): document backup-agent: add atomic journal append and confined undo application implementation notes in DEVLOG
- v0.5.0 (2021-05-12): backup-agent: add atomic journal append and confined undo application
- v0.6.0 (2021-08-09): backup-agent: add checksummed snapshot tool copying configured sources
- v0.7.0 (2021-08-14): document backup-agent: add snapshot verification for missing, changed, and extra files implementation...
- v0.8.0 (2021-08-21): record backup-agent: add snapshot verification for missing, changed, and extra files implementation notes...

## Next milestone
- v0.9.0: backup-agent: add snapshot verification for missing, changed, and extra files
