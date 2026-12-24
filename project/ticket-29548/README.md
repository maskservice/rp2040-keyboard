# Ticket 29548: Sort imports in rp2040-keyboard (batch 1)

- **ID**: ticket-29548
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-24

## Goal and scope

Sort import blocks (`ruff I001` only, preserving `requires-python = ">=3.8"`) in 14 files under `rp2040_keyboard/`, `tests/`, and `tools/diagnostics/`. Excluded `tests/test_diagnose_usb_device.py` (ruff Python 3.8 syntax warning) and root `boot-monitor.py` / `deploy.py`.

## Acceptance criteria

- [x] AC-01: `ruff check --no-cache --select I001` passes on all 14 files.
- [x] AC-02: `./project/governance-check.sh` and `py_compile` pass.
