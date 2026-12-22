"""Run with: python test_emoji_picker.py"""
import os
import subprocess
import tempfile
from importlib.machinery import SourceFileLoader

picker = SourceFileLoader("emoji_picker", "./emoji-picker").load_module()

ROWS = picker.read_emojis(f"{emoji}\t{group}\tsubgroup\t{name}\tkeywords\n" for emoji, group, name in (
    ("😀", "Smileys & Emotion", "grinning face"), ("☺️", "Smileys & Emotion", "smiling face"),
    ("☺", "Smileys & Emotion", "smiling face"), ("👋", "People & Body", "waving hand"),
    ("👋🏽", "People & Body", "waving hand: medium skin tone"), ("👱‍♀️", "People & Body", "woman: blond hair"),
    ("👱🏽‍♀️", "People & Body", "woman: medium skin tone, blond hair"), ("👩", "People & Body", "woman"),
    ("👩🏽", "People & Body", "woman: medium skin tone"), ("🏽", "Component", "medium skin tone")))


def tab(name, recent=()):
    return [row[0] for row in picker.list_tab(ROWS, name, recent)]


def tones(emoji):
    return [row[0] for row in picker.list_tones(ROWS, emoji)]


assert tab("😀") == ["😀", "☺️"]  # the copy without U+FE0F is dropped
assert tab("👋") == ["👋", "👱‍♀️", "👩"]
assert tab(picker.ALL) == ["😀", "☺️", "👋", "👱‍♀️", "👩"]
assert tab(picker.ALL, ["👋🏽", "👩", "gone"]) == ["👋🏽", "👩", "😀", "☺️", "👋", "👱‍♀️"]
assert tones("👋") == tones("👋🏽") == ["👋", "👋🏽"]
assert tones("👩") == ["👩", "👩🏽"]
assert tones("👱‍♀️") == ["👱‍♀️", "👱🏽‍♀️"]
assert tones("😀") == ["😀"]

GRID = [[str(number)] for number in range(120)]
assert picker.open_tones(GRID, "3", [["a"], ["b"]])[2:6] == [["2"], ["a"], ["b"], ["4"]]
for clicked in (55, 111):  # the last emoji of a page: its tones must not end up on the next page
    opened = picker.open_tones(GRID, str(clicked), [["a"], ["b"], ["c"]])
    assert opened[clicked - 2:clicked + 1] == [["a"], ["b"], ["c"]]
    assert sorted(opened) == sorted(GRID[:clicked] + GRID[clicked + 1:] + [["a"], ["b"], ["c"]])

assert picker.place("") == ("", "")
for caret, expected in {
        "DP-1 300 200 220 1920 1080": "x-offset: 300px; y-offset: 228px;",  # below the text cursor
        "DP-1 300 900 920 1920 1080": "x-offset: 300px; y-offset: 386px;",  # no room below: above
        "DP-1 1900 200 220 1920 1080": "x-offset: 1472px; y-offset: 228px;",  # right edge
        "DP-1 300 400 420 1280 720": "x-offset: 300px; y-offset: 214px;"}.items():  # no room at all
    screen, theme = picker.place(caret)
    assert screen == "DP-1" and expected in theme, theme

with tempfile.TemporaryDirectory() as folder:
    picker.RECENT_FILE = os.path.join(folder, "new", "recent")
    assert picker.read_recent() == []
    for emoji in "abcdefghijklmnopqrsa":
        picker.save_recent(emoji)
    assert picker.read_recent() == list("asrqponmlkjihgfe")
assert picker.layout_languages("us", "English (US)") == []
assert picker.layout_languages("ro", "Romanian (standard)") == ["ro"]
assert picker.layout_languages("ch", "French (Switzerland)") == ["fr"]
assert picker.layout_languages("no such layout", "") == []
assert "câine" in picker.read_words("ro")["🐶"]



def run_script(retv, data="0 -1 ", picked=None):
    """Return what the script mode prints: its options, and the emojis it lists."""
    with tempfile.NamedTemporaryFile("w+") as pipe, tempfile.NamedTemporaryFile("w", suffix=".tsv") as words:
        words.write("🐶\tcâine\n")
        words.flush()
        env = {**os.environ, "ROFI_RETV": str(retv), "ROFI_DATA": data, "EMOJI_PIPE": pipe.name,
               "EMOJI_WORDS": words.name, "EMOJI_RECENT": "", **({"ROFI_INFO": picked} if picked else {})}
        output = subprocess.run(["./emoji-picker"], env=env, capture_output=True, text=True, check=True).stdout
    lines = output.splitlines()
    options = dict(line[1:].split("\x1f", 1) for line in lines if line.startswith("\0"))
    return options, [line for line in lines if not line.startswith("\0")]


# a tab click keeps the list until the picker has cleared the search
everything = run_script(0)[1]
assert any("🐶" in row and "câine" in row for row in everything)
options, rows = run_script(picker.TAB_CLICKS + 1)
assert options["data"] == "0 1 " and len(rows) == len(everything)
options, rows = run_script(picker.OPEN_TAB, options["data"])
assert options["data"] == "1 -1 " and options["new-selection"] == "0" and len(rows) < len(everything)

print("ok")
