# Homelab Backup Agent with Rollback Journal

> Homelab operators want an agentic backup assistant that plans, executes, verifies, and can undo snapshot jobs without opaque shell scripts. This local CLI exposes snapshot, verify, and prune tools to a bounded planner, defaults to dry-run, records a reversible journal, and enforces retention and path policy with no external APIs. Every mutation can be rewound from the journal.

**Stack:** Agentic AI

**Status:** v0.14.0 development checkpoint (2024-03-28)

## Recent checkpoints
- v0.9.0 (2021-09-22): backup-agent: add snapshot verification for missing, changed, and extra files
- v0.10.0 (2022-02-27): backup-agent: add reversible retention pruning into trash with rollback-on-error
- v0.11.0 (2022-03-02): summarize backup-agent: add tool registry with descriptions and unified dispatch implementation notes in...
- v0.12.0 (2024-03-21): backup-agent: add tool registry with descriptions and unified dispatch
- v0.13.0 (2024-03-23): capture backup-agent: add bounded planner loop with dry-run events and journaled tool calls implementation...
- v0.14.0 (2024-03-28): polish backup-agent: add bounded planner loop with dry-run events and journaled tool calls implementation...

## Next milestone
- v0.15.0: backup-agent: add bounded planner loop with dry-run events and journaled tool calls
