# Ticket 017: Reject unknown modifiers before generating RP2040 config (PLF-006)

- **ID**: ticket-017
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-09

## Goal and scope

- Validate raw modifier tokens (`modifier_tokens`) before `normalize_modifiers()` strips unrecognized modifiers (`rp2040_keyboard/firmware/generator.py`, `rp2040_keyboard/firmware/validator.py`).
- Share `validate_submission()` and stable diagnostic code `RP2040-CONFIG-INVALID` (`CONFIG_INVALID`) across the Python library, `POST /api/validate`, `POST /api/generate`, and the URTLog adapter (`rp2040_keyboard/urtlog_adapter.py`, `rp2040_keyboard/urtlog-catalog.json`).
- Document `RP2040-CONFIG-INVALID` in `errors/catalog.json`, `errors/runbooks/RP2040-CONFIG-INVALID.md`, and `errors/README.md`, and add regression tests in `tests/test_validation_diagnostics.py`.
- Bump package version `0.0.18 -> 0.0.19` per `.governance/semver-policy.json`.

## Acceptance criteria

- [x] AC-01: Unknown or malformed modifiers are rejected identically by `validate_config`, `POST /api/validate`, `POST /api/generate`, and `urtlog_adapter`, logging `RP2040-CONFIG-INVALID` without leaking raw invalid values.
- [x] AC-02: `python3 -m pytest -q`, `make lint`, and SemVer check pass on the `ticket-017` worktree.
