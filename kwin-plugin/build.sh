#!/bin/bash
# Builds the KWin plugin into the given folder. KWin only loads a plugin that was built for its exact version.
set -euo pipefail
output=$(realpath "$1")
cd "$(dirname "$(readlink -f "$0")")"

includes=(-I/usr/include/kwin -I/usr/include/qt6)
for folder in /usr/include/KF6/KConfig*/ /usr/include/KF6/KWindowSystem/ /usr/include/qt6/Qt{Core,DBus,Gui,Qml,Quick,Widgets}; do
    includes+=("-I$folder")
done
/usr/lib/qt6/moc "${includes[@]}" caret.h -o "$output/moc_caret.cpp"
g++ -std=c++23 -O2 -fPIC -shared "${includes[@]}" -I. caret.cpp "$output/moc_caret.cpp" \
    -o "$output/emojicaret.so" -lkwin -lQt6DBus -lQt6Core
