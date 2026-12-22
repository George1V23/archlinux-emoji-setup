#!/bin/bash
# Installs the emoji picker for the current user, then asks for its shortcut key. Safe to run again.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"

die() { echo "Error: $*" >&2; exit 1; }

install_aur() {
    local helper dir
    for helper in paru yay; do
        if command -v "$helper" >/dev/null; then
            "$helper" -S --needed "$@"
            return
        fi
    done
    sudo pacman -S --needed base-devel git
    for package in "$@"; do
        dir=$(mktemp -d)
        git clone "https://aur.archlinux.org/$package.git" "$dir"
        (cd "$dir" && makepkg -si --needed)
        rm -rf "$dir"
    done
}

# Prints the packages that are not installed; pacman -T exits with 127 when there are any.
missing() { pacman -T "$@" || [ $? -eq 127 ]; }

main() {
    [ "$EUID" -ne 0 ] || die "run this as your normal user; it asks for sudo when needed"
    command -v pacman >/dev/null || die "this needs Arch Linux (pacman not found)"
    [[ "${XDG_CURRENT_DESKTOP:-}" == *KDE* && "${XDG_SESSION_TYPE:-}" == wayland ]] ||
        die "this needs a running KDE Plasma Wayland session"
    # Registering a shortcut in a session older than the installed KDE has crashed KWin.
    local running installed
    running=$(busctl --user call org.kde.KWin /KWin org.kde.KWin supportInformation | grep -oP 'KWin version: \K[0-9.]+' | head -1)
    installed=$(pacman -Q kwin | grep -oP '[0-9.]+(?=-)')
    [ "$running" = "$installed" ] ||
        die "KWin $running is running but $installed is installed; log out and back in, then run this again"

    local packages
    mapfile -t packages < <(missing rofi rofi-emoji wl-clipboard python-gobject noto-fonts-emoji gcc)
    [ ${#packages[@]} -eq 0 ] || sudo pacman -S --needed "${packages[@]}"
    mapfile -t packages < <(missing python-uinput)
    [ ${#packages[@]} -eq 0 ] || install_aur "${packages[@]}"

    if [ ! -w /dev/uinput ]; then
        echo "Giving the logged-in user access to /dev/uinput (needed to paste)"
        echo uinput | sudo tee /etc/modules-load.d/emoji-picker.conf >/dev/null
        echo 'KERNEL=="uinput", SUBSYSTEM=="misc", TAG+="uaccess", OPTIONS+="static_node=uinput"' |
            sudo tee /etc/udev/rules.d/60-emoji-picker.rules >/dev/null
        sudo modprobe uinput
        sudo udevadm control --reload
        sudo udevadm trigger --settle /dev/uinput
        [ -w /dev/uinput ] || echo "Note: log out and back in before using the picker."
    fi

    echo "Installing the KWin plugin that finds the text cursor"
    # The hook builds as root, so its source must be where only root can change it.
    local source=/usr/local/share/emoji-picker
    sudo install -Dm644 -t "$source" kwin-plugin/{caret.cpp,caret.h,metadata.json}
    sudo install -Dm755 -t "$source" kwin-plugin/build.sh
    sudo install -Dm644 -t /etc/pacman.d/hooks kwin-plugin/emoji-picker.hook
    sudo "$source/build.sh" /usr/lib/qt6/plugins/kwin/plugins
    busctl --user call org.kde.KWin /Plugins org.kde.KWin.Plugins LoadPlugin s emojicaret >/dev/null

    install -Dm755 emoji-picker ~/.local/bin/emoji-picker
    mkdir -p ~/.local/share/applications
    sed "s|@HOME@|$HOME|" emoji-picker.desktop > ~/.local/share/applications/emoji-picker.desktop
    kbuildsycoca6 >/dev/null 2>&1

    # A Logitech G910 can use one of its G-keys instead of a key combination.
    if grep -qsxE 'c32b|c335' /sys/bus/usb/devices/*/idProduct; then
        read -rp "Logitech G910 found. Use one of its G-keys for the picker? [y/N] " answer
        if [[ "$answer" == [yY]* ]]; then
            mapfile -t packages < <(missing g910-gkeys-git)
            if [ ${#packages[@]} -gt 0 ]; then
                install_aur "${packages[@]}"
                sudo udevadm control --reload
                sudo udevadm trigger
            fi
            ./set-shortcut --g910
            return
        fi
    fi
    ./set-shortcut
}

main
