import os
import shutil
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
DIST_DIR = PROJECT_ROOT / "dist"
BUILD_DIR = PROJECT_ROOT / "build"
SPEC_FILE = PROJECT_ROOT / "app.spec"
ENTRY_SCRIPT = PROJECT_ROOT / "app.py"


def remove_path(path: Path):
    if path.exists():
        if path.is_dir():
            shutil.rmtree(path)
            print(f"Removed directory: {path}")
        else:
            path.unlink()
            print(f"Removed file: {path}")


def main():
    print("Cleaning previous PyInstaller output...")
    remove_path(DIST_DIR)
    remove_path(BUILD_DIR)
    remove_path(SPEC_FILE)

    if not ENTRY_SCRIPT.exists():
        print(f"Error: entry script not found: {ENTRY_SCRIPT}")
        sys.exit(1)

    print("Running PyInstaller...")
    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--onefile",
        "--noconsole",
        "--name",
        "EduTrack",
        str(ENTRY_SCRIPT),
    ]

    result = subprocess.run(command, cwd=PROJECT_ROOT)
    if result.returncode != 0:
        print("PyInstaller build failed.")
        sys.exit(result.returncode)

    print("Build completed successfully.")
    print(f"Executable created in: {DIST_DIR}")


if __name__ == "__main__":
    main()
