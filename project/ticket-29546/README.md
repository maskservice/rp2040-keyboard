# Ticket 29546: Adopt new-project governance

- **ID**: ticket-29546
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-23

## Goal and scope

Migrate the old two-key governance scaffold to the published `wellmanifest/new-project` 0.20.184 package. The previous `AGENTS.md` held only the general new-project contract, which the managed file replaces. The version rises to 0.0.22 because `pyproject.toml` changes. Program code and tests are out of scope.

SESSION_EXECUTION_AUTHORIZATION: the owner asked on 2026-12-22 to adopt the wellmanifest standards that are worth adopting.

## Acceptance criteria

- [x] AC-01: `./project/governance-check.sh` passes on the ticket head.
- [x] AC-02: The existing tests still pass and every tracked code file belongs to one workstream.
- [x] AC-03: `standards/docs_report.py` passes.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 68/100 |
| Complexity | L |
| Estimated effort | 130 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
