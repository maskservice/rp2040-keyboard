# Ticket 29553: Preserve exception chaining in hal_manager (B904)

- **ID**: ticket-29553
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Add explicit `from e` exception chaining (`B904`) when raising `ValueError` in `rp2040_keyboard/hal_manager.py`.

`SESSION_EXECUTION_AUTHORIZATION`: Autonomous continuation (`"kontynuuj"`) performing verified `B904` exception-chaining fix in `maskservice/rp2040-keyboard`. Protected publication only.

## Acceptance criteria

- [x] AC-01: `ruff check --select B904 rp2040_keyboard/hal_manager.py` passes with 0 errors.
- [x] AC-02: `pytest` (worktree import) and `./project/governance-check.sh --no-cache` pass.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 48/100 |
| Complexity | M |
| Estimated effort | 44 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
