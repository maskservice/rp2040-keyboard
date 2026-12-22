# Ticket 020: Split the USB diagnosis of `deploy.py`

- **ID**: ticket-020
- **Owner**: agent:claude-code
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-22
- **Workstream**: application
- **Issue**: #24
- **Allocation note**: `project/new-ticket.sh` is absent in this `profile:baseline` repository; the canonical worktree and ticket files are created manually, as in ticket-019.

## Goal and scope

Give each check of `_diagnose_usb_device` its own method without changing commands, order or printed text.

## Acceptance criteria

- [x] AC-01: USB, block device, disk label and process checks are separate methods, each with CC <= 15.
- [x] AC-02: Old and new versions print the same text and run the same commands in 2880 patched combinations.
- [x] AC-03: `tests/test_deploy_usb_diagnosis.py` covers found, missing and failing commands without a keyboard.
- [x] AC-04: Version bumped `0.0.21 -> 0.0.22` in all three places.
