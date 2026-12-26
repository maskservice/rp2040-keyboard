# Ticket 29551: Remove unused stdlib imports in boot-monitor, deploy, and hal_manager

- **ID**: ticket-29551
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-26

## Goal and scope

Remove all 7 unused stdlib imports (`F401`) in `boot-monitor.py` (`os`, `subprocess`), `deploy.py` (`json`), and `rp2040_keyboard/hal_manager.py` (`os`, `time`, `asdict`, `dataclass`). No behavior changes.

## Acceptance criteria

- [x] AC-01: `ruff check --select F401,I001` passes on all 3 files, `PYTHONPATH=. pytest -q tests/` passes (`81 passed`), and `./project/governance-check.sh` passes under local and `--actor ci`.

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
| Estimated effort | 50 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
