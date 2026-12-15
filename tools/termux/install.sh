#!/data/data/com.termux/files/usr/bin/bash
# Eclipsebound: Ashen Throne — install and run on Android through Termux (no APK needed).
#
# Needs two apps from F-Droid or GitHub releases (not the Play Store build of Termux):
#   Termux        https://f-droid.org/packages/com.termux/
#   Termux:X11    https://github.com/termux/termux-x11/releases   (the screen the game draws on)
#
# Usage, inside Termux:
#   bash install.sh                 download the game from GitHub (public, no account needed)
#   bash install.sh game.zip        install from a zip you copied to the phone (no internet for the game)
# Afterwards start it with:  eclipsebound
set -e

REPO_ZIP="https://github.com/alirew182-collab/ECLIPSEBOUND-ASHEN-THRONE/archive/refs/heads/main.zip"
DEST="$HOME/eclipsebound"

say() { printf '\n\033[1;33m== %s\033[0m\n' "$1"; }

say "1/5 Termux packages (python, SDL2 for pygame, X11 display)"
pkg update -y
pkg install -y x11-repo
pkg install -y python termux-x11-nightly pulseaudio unzip wget \
    sdl2 sdl2-image sdl2-mixer sdl2-ttf freetype libjpeg-turbo libpng
# pygame: the prebuilt Termux package when it exists, otherwise build it with pip
if ! pkg install -y python-pygame 2>/dev/null; then
    pkg install -y clang pkg-config
    pip install pygame
fi
pip install "arabic-reshaper>=3.0"

say "2/5 Game files"
SRC="${1:-}"
TMP="$(mktemp -d)"
if [ -n "$SRC" ] && [ -f "$SRC" ]; then
    cp "$SRC" "$TMP/game.zip"
else
    wget -O "$TMP/game.zip" "$REPO_ZIP"
fi
unzip -q "$TMP/game.zip" -d "$TMP/unz"
TOP="$(find "$TMP/unz" -mindepth 1 -maxdepth 1 -type d | head -n 1)"
[ -f "$TOP/main.py" ] || { echo "main.py not found in the archive"; exit 1; }
if [ -d "$DEST" ]; then
    # keep saves and settings from an earlier install
    [ -d "$DEST/savegames" ] && cp -r "$DEST/savegames" "$TMP/savegames.keep"
    rm -rf "$DEST"
fi
mv "$TOP" "$DEST"
[ -d "$TMP/savegames.keep" ] && mkdir -p "$DEST/savegames" && cp -r "$TMP/savegames.keep/." "$DEST/savegames/"
rm -rf "$TMP"

say "3/5 Quick check (no window)"
cd "$DEST"
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python main.py --selftest | tail -n 3 || \
    echo "The self-test reported a problem; the game may still start. Send the lines above to the developer."

say "4/5 Launcher"
cat > "$PREFIX/bin/eclipsebound" <<'RUN'
#!/data/data/com.termux/files/usr/bin/bash
# Start the X11 display and sound, then the game. Open the Termux:X11 app to see it.
pulseaudio --start --exit-idle-time=-1 2>/dev/null || true
export PULSE_SERVER=127.0.0.1
pactl load-module module-native-protocol-tcp auth-ip-acl=127.0.0.1 auth-anonymous=1 >/dev/null 2>&1 || true
if ! pgrep -f "termux-x11 :1" >/dev/null; then
    termux-x11 :1 >/dev/null 2>&1 &
    sleep 2
fi
am start -n com.termux.x11/com.termux.x11.MainActivity >/dev/null 2>&1 || true
cd "$HOME/eclipsebound" && DISPLAY=:1 python main.py "$@"
RUN
chmod +x "$PREFIX/bin/eclipsebound"

say "5/5 Done"
echo "Start the game with:   eclipsebound"
echo "If the screen stays black, open the Termux:X11 app yourself."
