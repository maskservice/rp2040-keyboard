# Ticket 019: Reduce `keyscan.py` cyclomatic complexity

- **ID**: ticket-019
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-14
- **Workstream**: application
- **Allocation note**: `project/new-ticket.sh` is absent in this `profile:baseline` repository; canonical linked worktree `.worktrees/ticket-019--reduce-keyscan-complexity` and ticket files are created manually.

## Goal and scope

Decompose `keyscan.py` (where `_decode_multi_key` reached CC=82 and `main` reached CC=14) into focused helpers while preserving all existing terminal key/escape decoding output and fixing `ruff` lint violations.

## Acceptance criteria

- [x] AC-01: Split `_decode_multi_key` into `_decode_two_key`, `_decode_three_key`, `_decode_four_key`, `_decode_five_key`, and predicate helpers with identical decoded labels.
- [x] AC-02: Split `main` input draining and key output handling into `_drain_input`, `_handle_single_key`, and `_handle_multi_key`.
- [x] AC-03: Add `tests/test_keyscan.py` covering label/escape/multi-key decoding and AST complexity bounds (`CC <= 10`).
- [x] AC-04: Bump synchronized version `0.0.20 -> 0.0.21` in `VERSION`, `pyproject.toml`, and `rp2040_keyboard/__init__.py`.
- [x] AC-05: Pass `pytest`, `ruff check keyscan.py tests/test_keyscan.py`, and report `wellman check`.
