#!/usr/bin/env bash
# Android smoke test (CI): install the APK, launch it, wait, then check the process and the log.
# Usage: tools/android_smoke.sh <folder with the .apk>
set -u
PKG=org.eclipsebound.eclipsebound
mkdir -p smoke
APK=$(ls "$1"/*.apk | head -n 1)
echo "APK: $APK ($(du -h "$APK" | cut -f1))"
adb install -r "$APK" | tee smoke/install.txt
adb logcat -c
adb shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1
for t in 15 30 45 60; do
  sleep 15
  adb exec-out screencap -p > "smoke/screen_${t}s.png"
  echo "t=${t}s pid=$(adb shell pidof "$PKG" | tr -d '\r')"
done
# input: confirm the language (Enter), then the main menu should be on screen
adb shell input keyevent 66
sleep 10
adb exec-out screencap -p > smoke/screen_after_enter.png
adb shell input tap 320 160
sleep 6
adb exec-out screencap -p > smoke/screen_after_tap.png
adb logcat -d > smoke/logcat.txt
grep -E "python|SDL|Eclipsebound|AndroidRuntime" smoke/logcat.txt | tail -n 200 > smoke/logcat_game.txt || true
PID=$(adb shell pidof "$PKG" | tr -d '\r')
if [ -z "$PID" ]; then
  echo "::error title=android smoke::the game is not running 60 s after launch"; tail -n 60 smoke/logcat_game.txt; exit 1
fi
if grep -q "Traceback (most recent call last)" smoke/logcat.txt; then
  echo "::error title=android smoke::Python traceback in logcat"; grep -A 25 "Traceback" smoke/logcat.txt | head -n 60; exit 1
fi
echo "game process $PID alive after 60 s, no Python traceback"
