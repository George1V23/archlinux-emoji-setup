#!/bin/bash
# Builds the KWin plugin and installs it into the given folder. KWin only loads a plugin built for its exact version, so
# emoji-picker.hook runs this again after each KWin update.
set -euo pipefail
output=$(realpath "$1")
cd "$(dirname "$(readlink -f "$0")")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT

includes=(-I/usr/include/kwin -I/usr/include/qt6)
for folder in /usr/include/KF6/{KConfig*,KWindowSystem}/ /usr/include/qt6/Qt{Core,DBus,Gui,Qml,Quick,Widgets}; do
    includes+=("-I$folder")
done
if /usr/lib/qt6/moc "${includes[@]}" caret.h -o "$build/moc_caret.cpp" &&
    g++ -std=c++23 -O2 -fPIC -shared "${includes[@]}" -I. caret.cpp "$build/moc_caret.cpp" \
        -o "$build/emojicaret.so" -lkwin -lQt6DBus -lQt6Core; then
    install -Dm755 -t "$output" "$build/emojicaret.so"
else
    echo "The emoji picker plugin did not build, so the picker will open in the center of the screen."
fi
