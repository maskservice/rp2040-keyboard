# Ticket 29550: Replace bare excepts and fix Python 3.8 with syntax in test

- **ID**: ticket-29550
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-25

## Goal and scope

Replace all 5 bare `except:` clauses (`E722`) so `KeyboardInterrupt`/`SystemExit` are never swallowed, and replace Python 3.9+ parenthesized `with (` syntax in `tests/test_diagnose_usb_device.py` with Python 3.8-compatible syntax (matching `requires-python = ">=3.8"`).

- `deploy.py`: `except OSError:` (stat), `except (OSError, UnicodeDecodeError):` (`read_text`), `except Exception:` (outer fallback).
- `rp2040_keyboard/hal_manager.py`: `except (OSError, json.JSONDecodeError, ValueError):` (`json.load`).
- `tests/test_diagnose_usb_device.py`: backslash-continued `with` context managers.

## Acceptance criteria

- [x] AC-01: `ruff check --select F821,F822,F823,F811,E722` passes with 0 errors across the repo, `tests/` passes, and `./project/governance-check.sh` passes.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 52/100 |
| Complexity | M |
| Estimated effort | 54 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
