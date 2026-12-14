#!/usr/bin/env python3
"""Key scanner - listens for key presses and prints them. Ctrl+C to exit."""

import select
import signal
import sys
import termios
import tty

_ESCAPE_MAPPING = {
    "\x1b[A": "Up",
    "\x1b[B": "Down",
    "\x1b[C": "Right",
    "\x1b[D": "Left",
    "\x1b[H": "Home",
    "\x1b[F": "End",
    "\x1b[2~": "Insert",
    "\x1b[3~": "Delete",
    "\x1b[5~": "PageUp",
    "\x1b[6~": "PageDown",
    "\x1bOP": "F1",
    "\x1bOQ": "F2",
    "\x1bOR": "F3",
    "\x1bOS": "F4",
    "\x1b[15~": "F5",
    "\x1b[17~": "F6",
    "\x1b[18~": "F7",
    "\x1b[19~": "F8",
    "\x1b[20~": "F9",
    "\x1b[21~": "F10",
    "\x1b[23~": "F11",
    "\x1b[24~": "F12",
    # GP29 and similar terminals additional patterns
    "\x1b[1~": "Home",
    "\x1b[4~": "End",
    "\x1b[7~": "Home",
    "\x1b[8~": "End",
    # Function key variants
    "\x1b[11~": "F1",
    "\x1b[12~": "F2",
    "\x1b[13~": "F3",
    "\x1b[14~": "F4",
}


def _is_digit_code(code: int) -> bool:
    return 48 <= code <= 57


def _is_letter_code(code: int) -> bool:
    return (65 <= code <= 90) or (97 <= code <= 122)


def _drain_input(stream, timeout: float = 0.05) -> list[str]:
    """Read any immediately queued characters from ``stream``."""
    chars: list[str] = []
    while select.select([stream], [], [], timeout)[0]:
        next_ch = stream.read(1)
        if next_ch:
            chars.append(next_ch)
    return chars


def _write_line(text: str) -> None:
    sys.stdout.write(f"\r\x1b[K  {text}\r\n")
    sys.stdout.flush()


def _handle_single_key(ch: str, code: int) -> None:
    """Format and emit a single-byte key or terminal escape sequence."""
    if code == 27:
        seq = ch + "".join(_drain_input(sys.stdin))
        codes = [ord(c) for c in seq]
        label = _decode_escape(seq)
        _write_line(f"ESC seq: {label:<20s}  codes={codes}")
        return
    label = f"Ctrl+{chr(code + 64)}" if code < 32 else _label(ch, code)
    _write_line(f"key: {label:<20s}  char={repr(ch)}  code={code}")


def _handle_multi_key(key_buffer: list[str]) -> None:
    """Decode and emit a buffered multi-byte key combination."""
    codes = [ord(c) for c in key_buffer]
    label = _decode_multi_key(key_buffer, codes)
    _write_line(f"key: {label:<25s}  codes={codes}")
    if "Multi[" in label:
        _write_line(f"DEBUG: buffer={repr(''.join(key_buffer))}, codes={codes}")


def main() -> None:
    old_settings = termios.tcgetattr(sys.stdin)
    print("🎹 Keyscan: listening for key presses... (Ctrl+C to exit)")
    print("-" * 50)
    print("💡 Test kombinacji: Ctrl+Alt+1, Ctrl+Alt+A, etc.")
    print("-" * 50)

    def cleanup(signum=None, frame=None):
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
        print("\n" + "-" * 50)
        print("⏹  Keyscan stopped.")
        sys.exit(0)

    signal.signal(signal.SIGINT, cleanup)

    try:
        tty.setraw(sys.stdin.fileno())
        while True:
            if not select.select([sys.stdin], [], [], 0.1)[0]:
                continue
            ch = sys.stdin.read(1)
            if not ch:
                break
            code = ord(ch)
            if code == 3:
                cleanup()
            key_buffer = [ch, *_drain_input(sys.stdin)]
            if len(key_buffer) == 1:
                _handle_single_key(ch, code)
            else:
                _handle_multi_key(key_buffer)
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)


def _label(ch, code):
    if code < 32:
        return f"Ctrl+{chr(code + 64)}"
    if code == 32:
        return "Space"
    if code == 127:
        return "Backspace"
    return ch


def _decode_two_key(keys, codes):
    first, second = codes
    if first < 32:
        if _is_digit_code(second):
            return f"Ctrl+Alt+{chr(second)}"
        if _is_letter_code(second):
            return f"Ctrl+Alt+{chr(second).upper()}"
        if second == 27:
            return "Ctrl+Alt+[ESC]"
    return f"Multi: {repr(''.join(keys))}"


def _decode_three_key(codes):
    first, second, third = codes
    if first < 32 and second == 27:
        if _is_digit_code(third):
            return f"Ctrl+Alt+{chr(third)}"
        if _is_letter_code(third):
            return f"Ctrl+Alt+{chr(third).upper()}"
    if first == 27 and second == 91 and _is_digit_code(third):
        return f"Alt+{chr(third)} (possible Ctrl+Alt)"
    if first == 27 and _is_digit_code(second):
        return f"Alt+{chr(second)} (possible Ctrl+Alt)"
    return None


def _decode_four_key(codes):
    first, second, third, fourth = codes
    if first != 27 or second != 91:
        return None
    if third == 49 and _is_digit_code(fourth):
        return f"Alt+{chr(fourth)}"
    if _is_digit_code(third) and fourth == 126:
        return f"Alt+F{chr(third)}"
    if _is_digit_code(third) and _is_letter_code(fourth):
        return f"Alt+{chr(third)}+{chr(fourth).upper()}"
    return None


def _decode_five_key(codes):
    first, second, third, fourth, fifth = codes
    if first != 27 or second != 91:
        return None
    if third == 49 and _is_digit_code(fourth) and fifth == 126:
        return f"Ctrl+Alt+{chr(fourth)}"
    if _is_digit_code(third) and fourth == 59 and _is_digit_code(fifth):
        return f"Ctrl+Alt+{chr(fifth)}"
    return None


_MULTI_KEY_DECODERS = {
    3: _decode_three_key,
    4: _decode_four_key,
    5: _decode_five_key,
}


def _decode_multi_key(keys, codes):
    """Decode multi-key combinations like Ctrl+Alt+1."""
    if len(keys) == 2:
        return _decode_two_key(keys, codes)
    decoder = _MULTI_KEY_DECODERS.get(len(keys))
    if decoder is not None:
        decoded = decoder(codes)
        if decoded is not None:
            return decoded
    return f"Multi[{len(keys)}]: {repr(''.join(keys))} [codes: {codes}]"


def _decode_escape(seq):
    if seq in _ESCAPE_MAPPING:
        return _ESCAPE_MAPPING[seq]
    # Check for GP29-style function key patterns: ESC [ number ~
    if len(seq) >= 3 and seq.startswith("\x1b[") and seq.endswith("~"):
        num_part = seq[2:-1]
        if num_part.isdigit():
            return f"F{num_part}"
    if len(seq) == 2 and seq[0] == "\x1b":
        second = seq[1]
        if second.isdigit():
            return f"Alt+{second}"
        if second.isalpha():
            return f"Alt+{second.upper()}"
    return f"ESC+{repr(seq[1:])}"


if __name__ == "__main__":
    main()
