"""Check for the known macOS Qt startup failure without running OpenSCAD."""
import argparse
import os
from pathlib import Path
import platform
import plistlib
import shutil
import subprocess
import sys
from xml.parsers.expat import ExpatError


def openscad_executable():
    return (os.getenv("OPENSCAD") or shutil.which("openscad")
            or "/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD")


def startup_issue(command, cwd):
    if sys.platform != "darwin" or platform.machine() != "arm64":
        return None

    # A relative OPENSCAD override runs with the house as its working directory.
    if os.sep in command:
        executable = cwd / command
    else:
        search_path = os.pathsep.join(str(cwd / directory) for directory in os.get_exec_path())
        found = shutil.which(command, path=search_path)
        if not found:
            return None
        executable = Path(found)

    try:
        macos = executable.resolve().parent
        if macos.name != "MacOS" or macos.parent.name != "Contents":
            return None
        qt_core = macos.parent / "Frameworks/QtCore.framework"
        with (qt_core / "Resources/Info.plist").open("rb") as info:
            metadata = plistlib.load(info)
    except (OSError, RuntimeError, ValueError, ExpatError):
        return None
    if not isinstance(metadata, dict):
        return None
    version = str(metadata.get("CFBundleVersion", ""))
    if version.split(".")[:2] != ["6", "8"]:
        return None

    # Patched and Intel-only Qt builds can share the same bundle version.
    try:
        if b"hw.optional.neon\0" not in (qt_core / "QtCore").read_bytes():
            return None
    except OSError:
        return None

    probe = subprocess.run(["/usr/sbin/sysctl", "-n", "hw.optional.neon"],
                           capture_output=True, text=True, env={**os.environ, "LC_ALL": "C"})
    if probe.returncode and any(message in probe.stderr.lower()
                                for message in ("operation not permitted", "permission denied")):
        return (f"OpenSCAD bundles Qt {version} and the sandbox blocks hw.optional.neon. "
                "Request approval to run this build outside the sandbox.")
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("house", type=Path, help="House directory used by the build")
    args = parser.parse_args()
    issue = startup_issue(openscad_executable(), args.house.resolve())
    if issue:
        parser.exit(1, f"{issue}\n")


if __name__ == "__main__":
    main()
