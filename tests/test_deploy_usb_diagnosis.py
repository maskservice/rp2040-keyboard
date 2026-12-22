"""USB diagnosis of the deployer with every system command patched; no keyboard is needed."""
from types import SimpleNamespace

import pytest

import deploy

COMMANDS = [["lsusb"], ["lsblk", "-f"], ["ls", "-la", "/dev/disk/by-label/"], ["ps", "aux"]]


@pytest.fixture
def diagnose(monkeypatch, capsys):
    def run_with(outputs, device=None, info=None):
        calls = []

        def fake_run(command, **options):
            assert options == {"capture_output": True, "text": True, "timeout": 5}
            calls.append(command)
            output = outputs.get(command[0], "")
            if isinstance(output, Exception):
                raise output
            return SimpleNamespace(stdout=output, returncode=0)

        deployer = object.__new__(deploy.RP2040Deployer)
        monkeypatch.setattr(deploy.subprocess, "run", fake_run)
        monkeypatch.setattr(deployer, "_find_device_by_label", lambda label: device, raising=False)
        monkeypatch.setattr(deployer, "_get_udisks_info", lambda path: info, raising=False)
        deployer._diagnose_usb_device()
        return calls, capsys.readouterr().out

    return run_with


def test_device_found_skips_the_label_check(diagnose):
    calls, out = diagnose({"lsusb": "Bus 1 Waveshare RP2040\n", "lsblk": "sda1 vfat CIRCUITPY\n"})
    assert calls == [COMMANDS[0], COMMANDS[1], COMMANDS[3]]
    assert "✅ Znaleziono urządzenie USB: Bus 1 Waveshare RP2040" in out
    assert "✅ Znaleziono CIRCUITPY: sda1 vfat CIRCUITPY" in out
    assert "❌" not in out


def test_device_missing_runs_every_check_in_order(diagnose):
    calls, out = diagnose({"lsusb": "Bus 1 Mouse\n", "ps": "root usb-storage\n"})
    assert calls == COMMANDS
    order = [
        "❌ Nie znaleziono urządzenia RP2040",
        "Bus 1 Mouse",
        "❌ Nie znaleziono CIRCUITPY/RPI-RP2",
        "❌ Brak etykiet",
        "root usb-storage",
        "PODSUMOWANIE DIAGNOZY",
    ]
    positions = [out.index(text) for text in order]
    assert positions == sorted(positions)


def test_unmounted_label_prints_selected_disk_details(diagnose):
    info = "  IdLabel: RPI-RP2\n  Size: 1\n"
    _, out = diagnose({"ls": "RPI-RP2 -> ../../sda1\n"}, device="/dev/sda1", info=info)
    assert "Znaleziono etykietyty (ale nie zamontowane):\n      RPI-RP2 -> ../../sda1" in out
    assert "/dev/disk/by-label/CIRCUITPY -> /dev/sda1\n      IdLabel: RPI-RP2" in out
    assert "Size: 1" not in out


@pytest.mark.parametrize("failing", ["lsusb", "lsblk", "ls", "ps"])
def test_failed_command_does_not_stop_the_next_checks(diagnose, failing):
    calls, out = diagnose({failing: FileNotFoundError(failing)})
    expected = [c for c in COMMANDS if not (failing == "lsblk" and c[0] == "ls")]
    assert calls == expected
    assert ("Błąd sprawdzania USB: lsusb" in out) == (failing == "lsusb")
    assert ("Błąd sprawdzania urządzeń blokowych: lsblk" in out) == (failing == "lsblk")
    assert "PODSUMOWANIE DIAGNOZY" in out
