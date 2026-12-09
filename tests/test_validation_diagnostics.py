import io
import json
import logging
import sys

import pytest
from fastapi.testclient import TestClient

from rp2040_keyboard import urtlog_adapter, validate_config
from rp2040_keyboard.firmware import PadConfig
from rp2040_keyboard.web.app import create_app


@pytest.mark.parametrize(
    "modifier",
    [
        "Keycode.SHIFT+UNKNOWN_PRIVATE_VALUE",
        ["Keycode.SHIFT", "UNKNOWN_PRIVATE_VALUE"],
        ["Keycode.SHIFT", 7],
        4,
    ],
)
def test_invalid_modifier_is_rejected_before_generation(modifier, caplog, capsys):
    config = {"keys": [{"gpio": 1, "keycode": "Keycode.ONE", "modifier": modifier}]}
    assert validate_config(PadConfig.from_dict(config))[0] is False
    with TestClient(create_app()) as client:
        response = client.post("/api/validate", json=config)
        generated = client.post("/api/generate", json=config)
    assert response.status_code == 200
    assert response.json()["valid"] is False
    assert response.json()["errors"]
    result = generated.json()
    assert result["valid"] is False and result["code"] is None
    assert result["errors"] == response.json()["errors"]
    records = [r for r in caplog.records if getattr(r, "error_code", None)]
    assert [r.getMessage() for r in records] == ["RP2040-CONFIG-INVALID"]
    assert "UNKNOWN_PRIVATE_VALUE" not in caplog.text + capsys.readouterr().out


@pytest.mark.parametrize("modifier", ["", None, "CONTROL + Keycode.SHIFT", ["Keycode.ALT"]])
def test_valid_request_produces_no_rejection(modifier, caplog):
    config = {"keys": [{"gpio": 1, "keycode": "Keycode.ONE", "modifier": modifier}]}
    with caplog.at_level(logging.WARNING), TestClient(create_app()) as client:
        assert client.post("/api/validate", json=config).json() == {"valid": True, "errors": []}
        assert client.post("/api/generate", json=config).json()["valid"] is True
    assert not any(getattr(r, "error_code", None) for r in caplog.records)


def test_malformed_key_object_logs_rejection(caplog):
    with TestClient(create_app()) as client:
        validated = client.post("/api/validate", json={"keys": [None]}).json()
        generated = client.post("/api/generate", json={"keys": [None]}).json()
    assert validated["valid"] is False and validated["errors"]
    assert generated == {**validated, "code": None}
    assert [r.error_code for r in caplog.records if hasattr(r, "error_code")] == [
        "RP2040-CONFIG-INVALID"
    ]


def test_urtlog_adapter_emits_diagnostic_without_leaking_modifier(monkeypatch, capsys):
    payload = {"keys": [{"gpio": 1, "keycode": "Keycode.ONE", "modifier": "Keycode.UNKNOWN_MOD"}]}
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload)))
    urtlog_adapter.main()
    captured = capsys.readouterr()
    result = json.loads(captured.out)
    assert result["valid"] is False and result["errors"]
    assert "URTLOG_EVENT:" in captured.err
    assert "RP2040-CONFIG-INVALID" in captured.err
    assert "UNKNOWN_MOD" not in captured.err
