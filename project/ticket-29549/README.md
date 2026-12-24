# Ticket 29549: Sort imports in boot-monitor and deploy scripts

- **ID**: ticket-29549
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-24

## Goal and scope

Sort import blocks (`ruff I001` only, preserving `requires-python = ">=3.8"`) in `boot-monitor.py` and `deploy.py`. Zero behavioral or deployment changes.

## Acceptance criteria

- [x] AC-01: `ruff check --no-cache --select I001 boot-monitor.py deploy.py` passes.
- [x] AC-02: `./project/governance-check.sh` and `py_compile` pass.
