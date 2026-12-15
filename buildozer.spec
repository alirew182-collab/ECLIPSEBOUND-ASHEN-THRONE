# Android packaging for Eclipsebound (pygame + SDL2, no Kivy).
# Build on Linux/WSL or in CI (.github/workflows/android-build.yml):  buildozer android debug
# Status: experimental - the APK has not been verified on a device yet.

[app]
title = Eclipsebound: Ashen Throne
package.name = eclipsebound
package.domain = org.eclipsebound
source.dir = .
source.include_exts = py,png,jpg,json,ttf,otf,ogg,wav
source.exclude_dirs = tests,tools,build,builds,dist,release,reports,business,savegames,.github,.buildozer,__pycache__,native/eclipse_fx,native/bin,native/android
source.exclude_patterns = *.spec,*.bat,*.md
version = 0.10.0
requirements = python3,pygame,arabic-reshaper
orientation = landscape
fullscreen = 1
icon.filename = assets/gfx/app_icon.png
presplash.filename = assets/gfx/logo.png

android.api = 34
android.minapi = 24
android.archs = arm64-v8a, armeabi-v7a

# Rust post-processing library built by CI with cargo-ndk (see .github/workflows/android-build.yml).
# When it is missing the game uses the pygame-only post-processing.
android.add_libs_arm64_v8a = native/android/arm64-v8a/*.so
android.add_libs_armeabi_v7a = native/android/armeabi-v7a/*.so
android.accept_sdk_license = True
# saves live in the app's private storage (ANDROID_PRIVATE) - no storage permissions needed
android.permissions =
p4a.bootstrap = sdl2

[buildozer]
log_level = 2
warn_on_root = 1
