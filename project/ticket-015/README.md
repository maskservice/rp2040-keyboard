# Ticket 015: Add ticket status registry to manifest.json and reconcile merged ticket docs

- **ID**: ticket-015
- **Owner**: agent:antigravity
- **Status**: DONE
- **Created**: 2026-12-08

## Goal and scope

- Add `"ticket"` status/directory registry to `.governance/manifest.json` so `wellman check` (`worktree_overlap_check`) can inspect checkouts cleanly (`PLF-22327`).
- Mark already-merged `project/ticket-{005,006,008,011}/README.md` statuses as `DONE` and add `project/ticket-011/intent.json`.
