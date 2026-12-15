"""Build the eclipse_fx post-processing library and copy it to native/bin/.

    python native/build.py            # release build for this computer
    python native/build.py --test     # run the Rust unit tests first

Needs Rust (https://rustup.rs). On Windows the GNU toolchain is enough:
rustup-init -y --default-host x86_64-pc-windows-gnu --profile minimal
The game runs without the library; it then uses the pygame-only post-processing.
"""

import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CRATE = os.path.join(HERE, "eclipse_fx")
NAME = {"win32": "eclipse_fx.dll", "darwin": "libeclipse_fx.dylib"}.get(sys.platform, "libeclipse_fx.so")


def cargo():
    found = shutil.which("cargo")
    if found:
        return found
    home = os.path.join(os.path.expanduser("~"), ".cargo", "bin", "cargo.exe" if os.name == "nt" else "cargo")
    if os.path.exists(home):
        return home
    sys.exit("cargo not found: install Rust from https://rustup.rs")


def main():
    exe = cargo()
    if "--test" in sys.argv:
        subprocess.run([exe, "test", "--release"], cwd=CRATE, check=True)
    subprocess.run([exe, "build", "--release"], cwd=CRATE, check=True)
    out = os.path.join(HERE, "bin")
    os.makedirs(out, exist_ok=True)
    shutil.copy2(os.path.join(CRATE, "target", "release", NAME), os.path.join(out, NAME))
    print("built", os.path.join("native", "bin", NAME))


if __name__ == "__main__":
    main()
