"""Run with: python test_emoji_picker.py"""
import os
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

with tempfile.TemporaryDirectory() as folder:
    picker.RECENT_FILE = os.path.join(folder, "new", "recent")
    assert picker.read_recent() == []
    for emoji in "abcdefghijklmnopqrsa":
        picker.save_recent(emoji)
    assert picker.read_recent() == list("asrqponmlkjihgfe")
print("ok")
