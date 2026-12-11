# Ticket 018: Write and verify firmware.json in RP2040 deployment

- **ID**: ticket-018
- **Owner**: agent:opencode
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-11
- **Workstream**: application
- **Allocation note**: `project/new-ticket.sh` and `work_start_check.py` are
  absent in this repository. The human owner explicitly authorized continuing
  without the allocator; the canonical worktree layout and ticket files are
  used manually.

## Goal and scope

Make each RP2040 deployment self-describing so MaskFleet can verify firmware
drift instead of guessing from a stale flash.

- Add `rp2040_keyboard/firmware/manifest.py` with the
  `maskservice.rp2040-firmware/v1` schema, deterministic artifact hashes,
  pin-map extraction, write/read helpers and drift comparison.
- Write `firmware.json` to CIRCUITPY at the end of `deploy.py` (both the
  HAL-generated and static fallback paths).
- Add a read-only `deploy.py verify` command that regenerates the expected
  manifest from the current HAL and reports `firmware.json` drift without
  flashing.
- Keep the manifest consumed by `maskservice/update`
  `fleet_proxy.peripheral_inventory` (ticket-422) in sync: version,
  `source_commit`, `hal_sha256`, `code_sha256`, `boot_sha256`, `built_at`,
  canonical `pinmap` (`GP26`/`GP15`/`GP0`, 2 edges/detent, scroll 1).

## Acceptance criteria

- [x] AC-01: `build_manifest` produces the schema fields, SHA-256 hashes of the
  exact generated `code.py`/`boot.py` and the canonical encoder pin map.
- [x] AC-02: `write_manifest` / `read_manifest` round-trip on a CIRCUITPY-like
  directory and reject malformed manifests.
- [x] AC-03: `deploy_to_device` writes `firmware.json` in both the generated
  and static-fallback branches with version and source commit.
- [x] AC-04: `deploy.py verify` reads the deployed manifest, regenerates the
  expected one from HAL, and exits non-zero on version/pin-map/hash drift.
- [x] AC-05: New tests cover hashes, round-trip, validation and drift; existing
  firmware tests pass.
- [x] AC-06: `VERSION`, `pyproject.toml` and `rp2040_keyboard.__version__` are
  bumped together.

## Verification

- `pytest tests -q`: `70 passed`.
- `ruff check` on changed modules/tests and the Makefile lint selections: OK.
- Real displaynet01 deployment: `firmware.json` v0.0.20 with `code.py`
  SHA-256 `eb325e4e…`; `deploy.py verify --board=zero` exits 0; the update-side
  `peripheral_inventory.py --check` reports `connected (firmware 0.0.20)`.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
