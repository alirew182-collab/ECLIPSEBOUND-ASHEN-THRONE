ECLIPSEBOUND: ASHEN THRONE - Android (experimental)
===================================================

STATUS: NO VERIFIED APK EXISTS YET.
The game code supports Android (touch joystick and buttons, fullscreen landscape,
saves in private app storage), and buildozer.spec + .github/workflows/android-build.yml
describe the build. The APK has not been built and tested on a device so far:
the development PC has no Linux/WSL, JDK or Android NDK.

HOW TO BUILD
- GitHub: Actions -> "Android build (experimental)" -> Run workflow;
  the APK appears as the artifact "eclipsebound-android-debug-UNVERIFIED".
- Linux/WSL:  pip install buildozer "cython<3"  &&  buildozer android debug

TARGET
- Android 7.0+ (API 24), arm64-v8a / armeabi-v7a, landscape, touch screen.

TOUCH CONTROLS
- Left half of the screen: virtual joystick
- ATK attack, 1-4 skills, DASH, BLK (hold), +HP potion, E talk/travel, II pause
- Dialogues: tap to continue; Auto / Skip / Log buttons in the text box
