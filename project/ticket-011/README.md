# Ticket 011: EC11E09 half-cycle encoder decoding and GP26/GP15 pin debounce

- **ID**: ticket-011
- **Owner**: antigravity
- **Status**: IN_PROGRESS
- **Created**: 2026-12-03

## Goal and scope

Fix the CircuitPython `digitalio` quadrature fallback in `rp2040_keyboard/firmware/code.py` and `rp2040_keyboard/firmware/generator.py` for the half-cycle `EC11E09` rotary encoder on `MTE v100` wired via RJ45 to `panel9` (`GP26`, `GP15`, `GP0` without `C1–C3` filter capacitors):

- Use `ENCODER_EDGES_PER_DETENT = 2` (exposed via HAL `edges_per_detent = 2`) instead of `4` so each physical detent (`11 <-> 00`) emits 1 HID wheel step.
- Reset incomplete quadrature accumulators on idle at both resting states (`00` and `11`).
- Filter single-sample contact bounce glitches with `ENCODER_PIN_STABLE_SAMPLES = 2` (1 ms stability window at 0.5 ms loop rate).
- Update `README.md` default `SCROLL_SPEED = 1` documentation and add regression tests for EC11E09 half-cycle steps and single-sample glitch rejection.
