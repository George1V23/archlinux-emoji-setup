"""Run with: python test_set_shortcut.py"""
from importlib.machinery import SourceFileLoader

parse = SourceFileLoader("set_shortcut", "./set-shortcut").load_module().parse_shortcut

for text, code in {"Meta+Shift+E": 0x12000045, "ctrl + alt + j": 0x0C00004A, "Alt+F4": 0x09000033, "Pause": 0x01000008,
                   "Meta+.": 0x1000002E, "Meta+Space": 0x10000020, "F13": 0x0100003C}.items():
    assert parse(text) == code, text

for text in ("e", "Shift+E", "Space", "", "Meta+", "Bogus+Q", "Meta+Nope", "Meta+Shift+.", "F36", "Meta+é"):
    try:
        parse(text)
    except ValueError:
        continue
    raise AssertionError(f"accepted {text!r}")
print("ok")
