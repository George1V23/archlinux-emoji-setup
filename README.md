# Arch Linux emoji picker for KDE Plasma (Wayland)

Press a shortcut, pick an emoji from a phone-style grid that opens next to your text cursor, and it is typed there.
Built on [rofi](https://github.com/davatorium/rofi) and the emoji list from
[rofi-emoji](https://github.com/Mange/rofi-emoji).

## Install

You need Arch Linux (or a derivative with `pacman`) and a running KDE Plasma Wayland session.
After a system update, log out and back in first.

```bash
git clone https://github.com/George1V23/archlinux-emoji-setup.git
cd archlinux-emoji-setup
./install.sh
```

The installer:

1. installs what is missing: `rofi`, `rofi-emoji`, `wl-clipboard`, `python-gobject`, `noto-fonts-emoji`, `gcc`, and
   `python-uinput` from the AUR (with `paru`, `yay`, or plain `makepkg`);
2. gives the logged-in user access to `/dev/uinput` if needed;
3. builds and installs a small KWin plugin that tells the picker where your text cursor is, and a
   pacman hook that rebuilds it after each KWin update;
4. copies the picker to `~/.local/bin/emoji-picker` and adds it to the app menu;
5. asks which shortcut key opens it, and refuses a key that is already in use.

To change the key later, run `./set-shortcut`, or use System Settings > Shortcuts > Emoji Picker.

## Use

| Action | Result |
|---|---|
| Left click | Types the emoji, the picker stays open |
| Right click | Opens the skin tones next to the emoji, if it has any; right click them to close |
| Arrow keys, Enter | Move through the grid, type the highlighted emoji and close the picker |
| Mouse wheel, Page Up/Down | Turns the page |
| Click a tab, Ctrl+Tab | Switches category |
| Alt+F4, the shortcut again, or a click outside | Closes the picker |

Your app keeps the keyboard when the picker opens, so its text cursor stays visible. **Click the search bar to search.**
While you type there, the picker draws a blue text cursor in your app, where the emoji will go.
Opening another category clears the search.
You can search in English and in the language of your current keyboard layout: with a Romanian layout, both `dog` and
`câine` (or `caine`) find 🐶. The words come from KDE's own emoji picker, and nothing you type leaves your computer.
A search covers the open tab. The first tab (🔍) holds every emoji, with your last 16 on top.

## Logitech G910 G-keys

If a G910 is connected, the installer offers to use one of its G-keys, through
[g910-gkeys](https://github.com/JSubelj/g910-gkey-macro-support) (AUR `g910-gkeys-git`). For the Orion Spark
(`046d:c32b`) it also installs `g910/spark-fix.py`, because g910-gkeys 0.4.2 never turns off the Spark's F-key mode and
G1 to G9 keep acting as F1 to F9. It also makes the g910-gkeys service start after the desktop, because it otherwise
starts too early in the login to open any window, and restarts it whenever it stops, because after waking from sleep it
can quit before it gets access to the keyboard again. To change the G-key later, run `./set-shortcut --g910`.

## Good to know

- KWin only loads a plugin built for its exact version, so a pacman hook rebuilds it after each KWin update. If a new
  KWin version changes what the plugin uses, the rebuild fails and the picker opens in the center of the screen until
  you update this project.
- The picker also opens in the center in apps that do not report their text cursor. KDE apps do not report it when
  `QT_IM_MODULE` is set (often to `fcitx` or `ibus`). To fix that and keep the input method, put
  `QT_IM_MODULES="wayland;fcitx"` in `~/.config/environment.d/emoji-picker.conf`, log out and back in, and select the
  input method in System Settings > Virtual Keyboard. Qt 5 apps ignore this setting.
- Searching in your layout's language matches words and parts of words, not sentences.
- **Security:** access to `/dev/uinput` lets any program you run simulate key presses.
- The picker pastes with Shift+Insert, so each emoji replaces what was on your clipboard. If an app ignores
  Shift+Insert, paste with Ctrl+V.
- While the picker is open, Alt+F4 closes the picker instead of your app. If the picker is force-killed and Alt+F4 stops
  closing windows, open and close the picker once to restore it.
- If an emoji sometimes does not appear, raise the `time.sleep` values in `emoji-picker`.

## Uninstall

Remove the shortcut in System Settings > Shortcuts > Emoji Picker, then:

```bash
rm ~/.local/bin/emoji-picker ~/.local/share/applications/emoji-picker.desktop
rm -rf ~/.local/state/emoji-picker
sudo rm -f /usr/lib/qt6/plugins/kwin/plugins/emojicaret.so /etc/pacman.d/hooks/emoji-picker.hook
sudo rm -rf /usr/local/share/emoji-picker
sudo rm -f /etc/udev/rules.d/60-emoji-picker.rules /etc/modules-load.d/emoji-picker.conf
```

If you used a G-key, also remove its entry from `~/.config/g910-gkeys/config.json` and run
`systemctl --user restart g910-gkeys`.

## Test

`python test_set_shortcut.py` checks how shortcut names are read, and `python test_emoji_picker.py` what each tab lists
and which languages a keyboard layout searches.

## License

[MIT](LICENSE)
