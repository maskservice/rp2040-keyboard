"""Unit tests for RP2040Deployer._diagnose_usb_device without connected hardware."""

from __future__ import annotations

import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from deploy import RP2040Deployer


def _run_result(stdout: str) -> SimpleNamespace:
    return SimpleNamespace(stdout=stdout, stderr="", returncode=0)


def test_diagnose_usb_device_found(capsys) -> None:
    deployer = RP2040Deployer()
    responses = {
        ("lsusb",): _run_result("Bus 001 Device 005: ID 2e8a:0005 Waveshare RP2040\n"),
        ("lsblk", "-f"): _run_result("sda1 vfat CIRCUITPY /media/CIRCUITPY\n"),
        ("ps", "aux"): _run_result("root 123 usb-storage worker\n"),
    }

    def fake_run(cmd, capture_output=True, text=True, timeout=5):
        assert capture_output is True
        assert text is True
        assert timeout == 5
        return responses[tuple(cmd)]

    with patch("deploy.subprocess.run", side_effect=fake_run) as run_mock:
        deployer._diagnose_usb_device()

    assert [tuple(call.args[0]) for call in run_mock.call_args_list] == [
        ("lsusb",),
        ("lsblk", "-f"),
        ("ps", "aux"),
    ]
    out = capsys.readouterr().out
    assert "Znaleziono urządzenie USB" in out
    assert "Znaleziono CIRCUITPY" in out
    assert "Procesy USB/storage:" in out


def test_diagnose_usb_device_missing_checks_labels_and_udisks(capsys) -> None:
    deployer = RP2040Deployer()
    responses = {
        ("lsusb",): _run_result("Bus 001 Device 001: Linux Foundation root hub\n"),
        ("lsblk", "-f"): _run_result("nvme0n1p1 ext4 /\n"),
        ("ls", "-la", "/dev/disk/by-label/"): _run_result("CIRCUITPY -> ../../sda1\n"),
        ("ps", "aux"): _run_result("root 1 systemd\n"),
    }

    def fake_run(cmd, capture_output=True, text=True, timeout=5):
        assert timeout == 5
        return responses[tuple(cmd)]

    with (
        patch("deploy.subprocess.run", side_effect=fake_run) as run_mock,
        patch.object(deployer, "_find_device_by_label", side_effect=lambda label: "/dev/sda1" if label == "CIRCUITPY" else None),
        patch.object(deployer, "_get_udisks_info", return_value="IdLabel: CIRCUITPY\nMountPoints: /media/CIRCUITPY\n"),
    ):
        deployer._diagnose_usb_device()

    assert [tuple(call.args[0]) for call in run_mock.call_args_list] == [
        ("lsusb",),
        ("lsblk", "-f"),
        ("ls", "-la", "/dev/disk/by-label/"),
        ("ps", "aux"),
    ]
    out = capsys.readouterr().out
    assert "Nie znaleziono urządzenia RP2040/CircuitPython na USB" in out
    assert "Nie znaleziono CIRCUITPY/RPI-RP2 w systemie plików" in out
    assert "Znaleziono etykietyty (ale nie zamontowane):" in out
    assert "/dev/disk/by-label/CIRCUITPY -> /dev/sda1" in out
    assert "IdLabel: CIRCUITPY" in out
    assert "Brak widocznych procesów USB/storage" in out


def test_diagnose_usb_device_command_failure_does_not_abort_later_checks(capsys) -> None:
    deployer = RP2040Deployer()
    calls: list[tuple[str, ...]] = []

    def fake_run(cmd, capture_output=True, text=True, timeout=5):
        calls.append(tuple(cmd))
        if cmd[0] == "lsusb":
            raise subprocess.TimeoutExpired(cmd, timeout)
        if cmd[0] == "lsblk":
            raise RuntimeError("lsblk unavailable")
        return _run_result("root 1 systemd\n")

    with patch("deploy.subprocess.run", side_effect=fake_run):
        deployer._diagnose_usb_device()

    assert calls == [("lsusb",), ("lsblk", "-f"), ("ps", "aux")]
    out = capsys.readouterr().out
    assert "Błąd sprawdzania USB" in out
    assert "Błąd sprawdzania urządzeń blokowych: lsblk unavailable" in out
    assert "Brak widocznych procesów USB/storage" in out
