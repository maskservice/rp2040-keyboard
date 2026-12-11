"""Firmware manifest written to CIRCUITPY by the RP2040 deployer.

The manifest is consumed by ``maskservice/update`` ``fleet_proxy.peripheral_inventory``
to report the deployed release, source commit, artifact hashes and pin map.
It is intentionally small and depends only on the Python standard library plus
the firmware generator.

Deployment writes it next to ``code.py``/``boot.py`` as ``firmware.json``.
``deploy.py verify`` regenerates the expected manifest from HAL and compares it
without flashing the board.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from .boot_template import BOOT_PY
from .generator import generate_code_py

MANIFEST_SCHEMA = "maskservice.rp2040-firmware/v1"
FIRMWARE_FILE = "firmware.json"
REQUIRED_FIELDS = ("schema", "version", "built_at", "pinmap")
ARTIFACT_FIELDS = ("source_commit", "hal_sha256", "code_sha256", "boot_sha256")
PINMAP_KEYS = ("clk_gpio", "dt_gpio", "sw_gpio", "edges_per_detent", "scroll_speed")
SOURCE_COMMIT_ENV = "RP2040_SOURCE_COMMIT"
VERSION_ENV = "RP2040_FIRMWARE_VERSION"


class ManifestError(ValueError):
    """The firmware manifest is missing, unreadable or invalid."""


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def utc_now() -> str:
    return (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def project_version(project_root: Path) -> str:
    override = os.environ.get(VERSION_ENV, "").strip()
    if override:
        return override
    try:
        return (Path(project_root) / "VERSION").read_text(encoding="utf-8").strip() or "0.0.0"
    except OSError:
        return "0.0.0"


def project_source_commit(project_root: Path) -> str:
    override = os.environ.get(SOURCE_COMMIT_ENV, "").strip()
    if override:
        return override
    try:
        completed = subprocess.run(
            ["git", "-C", str(Path(project_root)), "rev-parse", "HEAD"],
            check=False,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        return "unknown"
    value = completed.stdout.strip()
    if completed.returncode != 0 or not value:
        return "unknown"
    return value


def config_fingerprint(config: Any) -> str:
    document = config.to_dict() if hasattr(config, "to_dict") else config
    return json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def pinmap_from_config(config: Any) -> dict[str, Any]:
    encoder = getattr(config, "encoder", None)
    if encoder is None:
        return {}
    return {
        "clk_gpio": int(encoder.clk_gpio),
        "dt_gpio": int(encoder.dt_gpio),
        "sw_gpio": int(encoder.sw_gpio),
        "edges_per_detent": int(getattr(encoder, "edges_per_detent", 2)),
        "scroll_speed": int(getattr(encoder, "scroll_speed", 1)),
    }


def _validate_pinmap(pinmap: Any) -> None:
    if not isinstance(pinmap, dict):
        raise ManifestError("firmware manifest pinmap must be an object")
    for key in PINMAP_KEYS:
        if key in pinmap and not isinstance(pinmap[key], int):
            raise ManifestError(f"firmware manifest pinmap.{key} must be an integer")


def _validate_artifacts(document: Mapping[str, Any]) -> None:
    for field in ARTIFACT_FIELDS:
        if field in document and not isinstance(document[field], str):
            raise ManifestError(f"firmware manifest {field} must be a string")


def validate_manifest(document: Any) -> dict[str, Any]:
    if not isinstance(document, dict):
        raise ManifestError("firmware manifest must be an object")
    if document.get("schema") != MANIFEST_SCHEMA:
        raise ManifestError("firmware manifest schema is invalid")
    missing = [field for field in REQUIRED_FIELDS if field not in document]
    if missing:
        raise ManifestError(f"firmware manifest is missing: {', '.join(missing)}")
    if not str(document.get("version") or "").strip():
        raise ManifestError("firmware manifest version is empty")
    if not str(document.get("built_at") or "").strip():
        raise ManifestError("firmware manifest built_at is empty")
    _validate_pinmap(document.get("pinmap"))
    _validate_artifacts(document)
    return dict(document)


def build_manifest(
    *,
    config: Any,
    code_text: str,
    boot_text: str,
    version: str,
    source_commit: str,
    built_at: str | None = None,
) -> dict[str, Any]:
    """Build the manifest for the exact artifacts being written to CIRCUITPY."""
    manifest = {
        "schema": MANIFEST_SCHEMA,
        "version": str(version).strip(),
        "source_commit": str(source_commit).strip(),
        "hal_sha256": sha256_text(config_fingerprint(config)),
        "code_sha256": sha256_text(code_text),
        "boot_sha256": sha256_text(boot_text),
        "built_at": built_at or utc_now(),
        "pinmap": pinmap_from_config(config),
    }
    return validate_manifest(manifest)


def expected_manifest(
    project_root: Path, config: Any, *, built_at: str | None = None
) -> dict[str, Any]:
    """Build the manifest expected from the current HAL and generator."""
    code_text = generate_code_py(config)
    boot_text = BOOT_PY.strip()
    return build_manifest(
        config=config,
        code_text=code_text,
        boot_text=boot_text,
        version=project_version(project_root),
        source_commit=project_source_commit(project_root),
        built_at=built_at,
    )


def manifest_path(device_path: str | Path) -> Path:
    return Path(device_path) / FIRMWARE_FILE


def write_manifest(device_path: str | Path, manifest: Mapping[str, Any]) -> Path:
    document = validate_manifest(dict(manifest))
    path = manifest_path(device_path)
    path.write_text(
        json.dumps(document, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return path


def read_manifest(device_path: str | Path) -> dict[str, Any]:
    path = manifest_path(device_path)
    raw = path.read_text(encoding="utf-8")
    try:
        document = json.loads(raw)
    except ValueError as exc:
        raise ManifestError(f"firmware.json is not valid JSON: {exc}") from exc
    return validate_manifest(document)


def manifest_drift(
    expected: Mapping[str, Any], actual: Mapping[str, Any]
) -> list[str]:
    """Return human-readable differences; built_at is intentionally ignored."""
    drift: list[str] = []
    for field in ("version", "source_commit", "hal_sha256", "code_sha256", "boot_sha256"):
        expected_value = str(expected.get(field) or "").strip()
        actual_value = str(actual.get(field) or "").strip()
        if expected_value and actual_value != expected_value:
            drift.append(f"{field} {actual_value or 'unknown'} != {expected_value}")
    expected_pinmap = expected.get("pinmap") if isinstance(expected.get("pinmap"), dict) else {}
    actual_pinmap = actual.get("pinmap") if isinstance(actual.get("pinmap"), dict) else {}
    for key in PINMAP_KEYS:
        if key in expected_pinmap and actual_pinmap.get(key) != expected_pinmap[key]:
            drift.append(f"pinmap.{key}={actual_pinmap.get(key)} != {expected_pinmap[key]}")
    return drift


def verify_manifest(
    device_path: str | Path, expected: Mapping[str, Any]
) -> tuple[list[str], dict[str, Any] | None]:
    """Read firmware.json and compare it with an expected manifest."""
    try:
        actual = read_manifest(device_path)
    except (OSError, ManifestError) as exc:
        return [f"firmware.json: {exc}"], None
    return manifest_drift(expected, actual), actual
