#!/usr/bin/env python3
import shutil
import subprocess
import sys

print("Python:", sys.version.split()[0])
for name, args in [("git", ["--version"]), ("kicad-cli", ["version"])]:
    path = shutil.which(name)
    if path is None:
        print(name + ": NOT INSTALLED (no validation claimed)")
        continue
    p = subprocess.run([path, *args], capture_output=True, text=True, check=False)
    print(name + ": " + ((p.stdout or p.stderr).strip() if p.returncode == 0 else "version check failed"))
print("CubeMX and PX4 toolchain: verify separately for G1/G3")
sys.exit(0 if sys.version_info >= (3, 10) and shutil.which("git") else 1)
