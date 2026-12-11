"""
Firmware module for RP2040-One HID Keypad
==========================================

Contains CircuitPython code generation and validation logic.
"""

from .boot_template import BOOT_PY
from .generator import (
    AVAILABLE_GPIOS,
    KEYCODES,
    MODIFIERS,
    EncoderConfig,
    KeyConfig,
    PadConfig,
    generate_code_py,
)
from .manifest import (
    FIRMWARE_FILE,
    MANIFEST_SCHEMA,
    build_manifest,
    expected_manifest,
    manifest_drift,
    read_manifest,
    validate_manifest,
    verify_manifest,
    write_manifest,
)
from .validator import validate_config

__all__ = [
    "generate_code_py",
    "PadConfig",
    "KeyConfig",
    "EncoderConfig",
    "validate_config",
    "KEYCODES",
    "MODIFIERS",
    "AVAILABLE_GPIOS",
    "BOOT_PY",
    "FIRMWARE_FILE",
    "MANIFEST_SCHEMA",
    "build_manifest",
    "expected_manifest",
    "manifest_drift",
    "read_manifest",
    "validate_manifest",
    "verify_manifest",
    "write_manifest",
]


def generate_firmware(config: PadConfig) -> tuple[str, str]:
    """Generate complete firmware (boot.py + code.py) for given configuration."""
    is_valid, errors = validate_config(config)
    if not is_valid:
        raise ValueError(f"Invalid configuration: {errors}")

    code_py = generate_code_py(config)
    return BOOT_PY.strip(), code_py
