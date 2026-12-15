from pathlib import Path
import plistlib
from subprocess import CompletedProcess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts.openscad import openscad_executable, startup_issue


class OpenSCADStartupTest(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.house = Path(scratch.name)
        contents = self.house / "OpenSCAD.app/Contents"
        executable = contents / "MacOS/OpenSCAD"
        executable.parent.mkdir(parents=True)
        executable.touch()
        executable.chmod(0o755)
        self.command = self.house / "bin/custom-scad"
        self.command.parent.mkdir()
        self.command.symlink_to(executable)
        self.qt_core = contents / "Frameworks/QtCore.framework"
        (self.qt_core / "Resources").mkdir(parents=True)
        self.write_qt()

    def write_qt(self, version="6.8.5", binary=b"hw.optional.neon\0"):
        with (self.qt_core / "Resources/Info.plist").open("wb") as info:
            plistlib.dump({"CFBundleVersion": version}, info)
        (self.qt_core / "QtCore").write_bytes(binary)

    def test_denied_probe_follows_bare_override_and_symlink(self):
        with (patch("scripts.openscad.sys.platform", "darwin"),
              patch("scripts.openscad.platform.machine", return_value="arm64"),
              patch.dict("os.environ", {"OPENSCAD": "custom-scad", "PATH": "bin"}),
              patch("scripts.openscad.subprocess.run",
                    return_value=CompletedProcess([], 1, "", "sysctl: Operation not permitted")) as run):
            self.assertIn("Qt 6.8.5", startup_issue(openscad_executable(), self.house))
            run.assert_called_once()
            self.assertEqual(run.call_args.args[0], ["/usr/sbin/sysctl", "-n", "hw.optional.neon"])

    def test_allowed_probe_and_other_failures_proceed(self):
        with (patch("scripts.openscad.sys.platform", "darwin"),
              patch("scripts.openscad.platform.machine", return_value="arm64"),
              patch("scripts.openscad.subprocess.run") as run):
            for result in (CompletedProcess([], 0, "1", ""),
                           CompletedProcess([], 1, "", "sysctl: unknown oid")):
                with self.subTest(result=result):
                    run.return_value = result
                    self.assertIsNone(startup_issue("bin/custom-scad", self.house))

    def test_newer_or_patched_qt_and_intel_macs_skip_probe(self):
        with (patch("scripts.openscad.sys.platform", "darwin"),
              patch("scripts.openscad.platform.machine") as machine,
              patch("scripts.openscad.subprocess.run") as run):
            for arch, version, binary in (("arm64", "6.10.0", b""),
                                          ("arm64", "6.8.5", b""),
                                          ("x86_64", "6.8.5", b"hw.optional.neon\0")):
                with self.subTest(arch=arch, version=version):
                    machine.return_value = arch
                    self.write_qt(version, binary)
                    self.assertIsNone(startup_issue(str(self.command), self.house))
            run.assert_not_called()
