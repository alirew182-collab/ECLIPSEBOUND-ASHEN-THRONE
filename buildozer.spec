[app]

# (str) Title of your application
title = Eclipsebound

# (str) Package name
package.name = eclipsebound

# (str) Package domain (needed for android/ios packaging)
package.domain = com.eclipestudio

# (str) Source code where the main.py lives
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas,json,txt,md

# (list) Source files to exclude
source.exclude_exts = spec

# (list) Source files to exclude (experimental)
source.exclude_patterns = __pycache__,.git,*.pyc,build,dist,release,reports

# (str) Application versioning (method 1)
version = 1.0

# (str) Application versioning (method 2)
version.build = 1

# (str) Application backend
# (e.g. kivy, pygame, sdl2, etc.)
backend = kivy

# (str) Preset name to use for android
# (e.g. googleplay, amazon, etc.)
#preset = googleplay

# (str) Android NDK version
#android.ndk = 23.2.8568313

# (str) Android SDK version
#android.sdk = 33

# (str) Android API level
android.api = 33

# (str) Android minimum API level
android.minapi = 24

# (str) Android NDK version to use
#android.ndk_ver = 23.2.8568313

# (bool) Copy libs instead of making a new .so file
android.copy_libs = 1

# (str) Android entry point
android.entrypoint = org.kivy.android.PythonActivity

# (str) Android app theme
android.apptheme = "@android:style/Theme.NoTitleBar"

# (list) Permissions
android.permissions = INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE

# (str) Android archs
android.archs = arm64-v8a, armeabi-v7a

# (bool) Whether to sign the app
android.debug = 1

# (str) Android buildozer spec
buildozer.spec = buildozer.spec

# (str) Python requirements
requirements = python3,kivy

# (str) Android source files to include
android.source.include_exts = py,png,jpg,kv,atlas,json,txt,md

# (str) Android source files to exclude
android.source.exclude_exts = spec

# (str) Android source files to exclude (experimental)
android.source.exclude_patterns = __pycache__,.git,*.pyc,build,dist,release,reports

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug)
log_level = 2

# (int) Display warning if buildozer is run as root
warn_on_root = 1

# (str) Path to buildozer working directory
build_dir = .buildozer

# (str) Path to buildozer output directory
output_dir = dist

# (str) Path to buildozer cache directory
cache_dir = ~/.buildozer

# (str) Path to Android SDK
android.sdk_dir = ~/Android/Sdk

# (str) Path to Android NDK
android.ndk_dir = ~/Android/Sdk/ndk

[android]

# (str) Android archs
archs = arm64-v8a, armeabi-v7a

# (str) Android API level
api = 33

# (str) Android minimum API level
minapi = 24

# (bool) Whether to sign the app
debug = 1

# (str) Android entry point
entrypoint = org.kivy.android.PythonActivity

# (str) Android app theme
apptheme = "@android:style/Theme.NoTitleBar"

# (list) Permissions
permissions = INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE

# (str) Android source files to include
source.include_exts = py,png,jpg,kv,atlas,json,txt,md

# (str) Android source files to exclude
source.exclude_exts = spec

# (str) Android source files to exclude (experimental)
source.exclude_patterns = __pycache__,.git,*.pyc,build,dist,release,reports

[android:dependencies]

# (list) Python dependencies for Android
#requirements = python3,kivy

[android:permissions]

# (list) Android permissions
permissions = INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE

[android:service]

# (str) Android service entry point
entrypoint = org.kivy.android.PythonService

# (str) Android service theme
theme = "@android:style/Theme.NoTitleBar"

# (list) Android service permissions
permissions = INTERNET

[ios]

# (str) iOS deployment target
ios.deployment_target = 13.0

# (str) iOS code signing identity
codesign_identity = 

# (str) iOS provisioning profile
provisioning_profile = 

# (bool) Whether to enable bitcode
enable_bitcode = 0

[windows]

# (str) Windows entry point
entrypoint = main.py

# (str) Windows icon
icon = assets/gfx/app_icon.png

[macos]

# (str) macOS entry point
entrypoint = main.py

# (str) macOS icon
icon = assets/gfx/app_icon.png