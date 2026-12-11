"""Tests for the CircuitPython firmware manifest and deploy stamp."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

import deploy
from rp2040_keyboard.firmware.boot_template import BOOT_PY
from rp2040_keyboard.firmware.generator import generate_code_py
from rp2040_keyboard.firmware.manifest import (
    FIRMWARE_FILE,
    MANIFEST_SCHEMA,
    ManifestError,
    build_manifest,
    expected_manifest,
    manifest_drift,
    read_manifest,
    sha256_text,
    validate_manifest,
    verify_manifest,
    write_manifest,
)
from rp2040_keyboard.hal_models import EncoderConfig, KeyConfig, PadConfig

REPO_ROOT = Path(__file__).resolve().parents[1]
BUILT_AT = "2026-12-11T12:00:00Z"


def _config() -> PadConfig:
    return PadConfig(
        keys=[
            KeyConfig(
                gpio=14,
                keycode="Keycode.SIX",
                modifier="Keycode.CONTROL+Keycode.ALT",
                label="Ctrl+Alt+6",
            )
        ],
        encoder=EncoderConfig(
            clk_gpio=26,
            dt_gpio=15,
            sw_gpio=0,
            scroll_speed=1,
            debounce_ms=5,
            edges_per_detent=2,
        ),
    )


def _manifest(config: PadConfig | None = None, **overrides: object) -> dict[str, object]:
    config = config or _config()
    manifest = build_manifest(
        config=config,
        code_text=generate_code_py(config),
        boot_text=BOOT_PY.strip(),
        version="0.0.20",
        source_commit="beb4ee8c19074e358b4942b964ff19e4931a7621",
        built_at=BUILT_AT,
    )
    manifest.update(overrides)
    return manifest


def test_build_manifest_hashes_artifacts_and_pinmap() -> None:
    config = _config()
    code_text = generate_code_py(config)
    boot_text = BOOT_PY.strip()

    manifest = _manifest(config)

    assert manifest["schema"] == MANIFEST_SCHEMA
    assert manifest["version"] == "0.0.20"
    assert manifest["code_sha256"] == sha256_text(code_text)
    assert manifest["boot_sha256"] == sha256_text(boot_text)
    assert manifest["pinmap"] == {
        "clk_gpio": 26,
        "dt_gpio": 15,
        "sw_gpio": 0,
        "edges_per_detent": 2,
        "scroll_speed": 1,
    }
    assert len(manifest["hal_sha256"]) == 64


def test_write_and_read_manifest_roundtrip(tmp_path: Path) -> None:
    manifest = _manifest()

    path = write_manifest(tmp_path, manifest)

    assert path == tmp_path / FIRMWARE_FILE
    assert read_manifest(tmp_path) == manifest
    assert json.loads(path.read_text(encoding="utf-8"))["schema"] == MANIFEST_SCHEMA


def test_validate_manifest_rejects_invalid_documents() -> None:
    with pytest.raises(ManifestError):
        validate_manifest({"schema": MANIFEST_SCHEMA})
    with pytest.raises(ManifestError):
        validate_manifest({**_manifest(), "schema": "wrong"})
    with pytest.raises(ManifestError):
        validate_manifest({**_manifest(), "pinmap": "GP26"})
    with pytest.raises(ManifestError):
        validate_manifest({**_manifest(), "pinmap": {"clk_gpio": "26"}})


def test_manifest_drift_ignores_built_at_but_reports_version_and_pinmap() -> None:
    expected = _manifest()
    actual = _manifest(built_at="2027-01-01T00:00:00Z")

    assert manifest_drift(expected, actual) == []

    actual = _manifest(version="0.0.19", pinmap={**_manifest()["pinmap"], "clk_gpio": 0})
    drift = manifest_drift(expected, actual)

    assert any("version 0.0.19 != 0.0.20" in item for item in drift)
    assert "pinmap.clk_gpio=0 != 26" in drift


def test_expected_manifest_uses_project_version_and_source_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "VERSION").write_text("0.0.20\n", encoding="utf-8")
    monkeypatch.setenv("RP2040_SOURCE_COMMIT", "deadbeef")
    config = _config()

    manifest = expected_manifest(tmp_path, config, built_at=BUILT_AT)

    assert manifest["version"] == "0.0.20"
    assert manifest["source_commit"] == "deadbeef"
    assert manifest["code_sha256"] == sha256_text(generate_code_py(config))
    assert manifest["boot_sha256"] == sha256_text(BOOT_PY.strip())


def test_verify_manifest_reports_missing_and_stale_firmware(tmp_path: Path) -> None:
    expected = _manifest()

    drift, actual = verify_manifest(tmp_path, expected)
    assert actual is None
    assert drift and drift[0].startswith("firmware.json:")

    write_manifest(tmp_path, expected)
    assert verify_manifest(tmp_path, expected) == ([], expected)

    write_manifest(tmp_path, _manifest(version="0.0.19"))
    drift, actual = verify_manifest(tmp_path, expected)
    assert actual is not None
    assert any("version 0.0.19 != 0.0.20" in item for item in drift)


def test_deployer_stamp_writes_manifest_from_actual_artifacts(tmp_path: Path) -> None:
    config = _config()
    code_text = generate_code_py(config)
    boot_text = BOOT_PY.strip()
    fake = SimpleNamespace(project_root=REPO_ROOT, _sync_path=lambda path: None)

    manifest = deploy.RP2040Deployer._write_deployment_manifest(
        fake, tmp_path, config, code_text, boot_text
    )

    assert manifest["version"] == (REPO_ROOT / "VERSION").read_text(encoding="utf-8").strip()
    assert manifest["code_sha256"] == hashlib.sha256(code_text.encode()).hexdigest()
    assert read_manifest(tmp_path) == manifest
