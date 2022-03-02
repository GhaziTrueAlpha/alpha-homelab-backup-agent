# Homelab Backup Agent with Rollback Journal

> Homelab operators want an agentic backup assistant that plans, executes, verifies, and can undo snapshot jobs without opaque shell scripts. This local CLI exposes snapshot, verify, and prune tools to a bounded planner, defaults to dry-run, records a reversible journal, and enforces retention and path policy with no external APIs. Every mutation can be rewound from the journal.

**Stack:** Agentic AI

**Status:** v0.11.0 development checkpoint (2022-03-02)

## Recent checkpoints
- v0.6.0 (2021-08-09): backup-agent: add checksummed snapshot tool copying configured sources
- v0.7.0 (2021-08-14): document backup-agent: add snapshot verification for missing, changed, and extra files implementation...
- v0.8.0 (2021-08-21): record backup-agent: add snapshot verification for missing, changed, and extra files implementation notes...
- v0.9.0 (2021-09-22): backup-agent: add snapshot verification for missing, changed, and extra files
- v0.10.0 (2022-02-27): backup-agent: add reversible retention pruning into trash with rollback-on-error
- v0.11.0 (2022-03-02): summarize backup-agent: add tool registry with descriptions and unified dispatch implementation notes in...

## Next milestone
- v0.12.0: backup-agent: add tool registry with descriptions and unified dispatch
