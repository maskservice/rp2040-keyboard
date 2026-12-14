"""Unit tests and complexity guards for keyscan.py (ticket-019)."""

import ast
from pathlib import Path

import keyscan


def _ast_cc(node: ast.AST) -> int:
    cc = 1
    branch_nodes = (
        ast.If,
        ast.While,
        ast.For,
        ast.AsyncFor,
        ast.ExceptHandler,
        ast.With,
        ast.AsyncWith,
        ast.IfExp,
        ast.Assert,
    )
    for child in ast.walk(node):
        if isinstance(child, branch_nodes):
            cc += 1
        elif isinstance(child, ast.BoolOp):
            cc += len(child.values) - 1
        elif isinstance(child, ast.comprehension):
            cc += 1 + len(child.ifs)
    return cc


def test_label_special_and_regular_chars():
    assert keyscan._label("\x01", 1) == "Ctrl+A"
    assert keyscan._label(" ", 32) == "Space"
    assert keyscan._label("\x7f", 127) == "Backspace"
    assert keyscan._label("x", ord("x")) == "x"


def test_decode_escape_known_and_pattern_sequences():
    assert keyscan._decode_escape("\x1b[A") == "Up"
    assert keyscan._decode_escape("\x1bOP") == "F1"
    assert keyscan._decode_escape("\x1b[29~") == "F29"
    assert keyscan._decode_escape("\x1b5") == "Alt+5"
    assert keyscan._decode_escape("\x1ba") == "Alt+A"
    assert keyscan._decode_escape("\x1b?") == "ESC+'?'"


def test_decode_multi_key_two_key_patterns():
    assert keyscan._decode_multi_key(["\x01", "1"], [1, ord("1")]) == "Ctrl+Alt+1"
    assert keyscan._decode_multi_key(["\x01", "a"], [1, ord("a")]) == "Ctrl+Alt+A"
    assert keyscan._decode_multi_key(["\x01", "\x1b"], [1, 27]) == "Ctrl+Alt+[ESC]"
    assert keyscan._decode_multi_key(["a", "b"], [ord("a"), ord("b")]) == "Multi: 'ab'"


def test_decode_multi_key_three_key_patterns():
    assert keyscan._decode_multi_key(["\x01", "\x1b", "3"], [1, 27, ord("3")]) == "Ctrl+Alt+3"
    assert keyscan._decode_multi_key(["\x01", "\x1b", "b"], [1, 27, ord("b")]) == "Ctrl+Alt+B"
    assert (
        keyscan._decode_multi_key(["\x1b", "[", "7"], [27, 91, ord("7")])
        == "Alt+7 (possible Ctrl+Alt)"
    )
    assert (
        keyscan._decode_multi_key(["\x1b", "2", "z"], [27, ord("2"), ord("z")])
        == "Alt+2 (possible Ctrl+Alt)"
    )
    assert keyscan._decode_multi_key(["a", "b", "c"], [97, 98, 99]).startswith("Multi[3]:")


def test_decode_multi_key_four_and_five_key_patterns():
    assert keyscan._decode_multi_key(
        ["\x1b", "[", "1", "4"], [27, 91, 49, ord("4")]
    ) == "Alt+4"
    assert keyscan._decode_multi_key(
        ["\x1b", "[", "5", "~"], [27, 91, ord("5"), 126]
    ) == "Alt+F5"
    assert keyscan._decode_multi_key(
        ["\x1b", "[", "2", "x"], [27, 91, ord("2"), ord("x")]
    ) == "Alt+2+X"
    assert keyscan._decode_multi_key(
        ["\x1b", "[", "1", "7", "~"], [27, 91, 49, ord("7"), 126]
    ) == "Ctrl+Alt+7"
    assert keyscan._decode_multi_key(
        ["\x1b", "[", "1", ";", "9"], [27, 91, ord("1"), 59, ord("9")]
    ) == "Ctrl+Alt+9"
    assert keyscan._decode_multi_key(list("abcdef"), [ord(c) for c in "abcdef"]).startswith(
        "Multi[6]:"
    )


def test_keyscan_remains_modular_and_low_complexity():
    source = Path(keyscan.__file__).read_text(encoding="utf-8")
    assert len(source.splitlines()) <= 500
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            cc = _ast_cc(node)
            assert cc <= 10, f"{node.name} CC={cc} exceeds 10"
