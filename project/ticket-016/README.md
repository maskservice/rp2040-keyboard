# Ticket 016: Isolate FastAPI instances in create_app() (PLF-004)

- **ID**: ticket-016
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-09

## Goal and scope

- Move `rp2040_keyboard/web/app.py` routes onto a module-level `APIRouter()` and have `create_app()` construct and return an isolated `FastAPI` instance each call while preserving the exported module-level `app = create_app()` (`PLF-004`).
- Expand `test_web_create_app_contract` in `tests/test_rp2040_keyboard.py` to verify per-instance state isolation, shared OpenAPI paths, and `/api/keycodes` responses.
- Bump package version `0.0.17 -> 0.0.18` per `.governance/semver-policy.json`.

## Acceptance criteria

- [x] AC-01: `python3 -m pytest -q`, `make lint`, and `check_bump.py` pass in the `ticket-016` worktree.
