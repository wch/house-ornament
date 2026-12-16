"""Exercise project creation without Blender, OpenSCAD, network calls or slicing."""
from contextlib import redirect_stderr
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from scripts.ornament import House, house_parser, parse_house_args

ROOT = Path(__file__).resolve().parents[1]
START = ROOT / "skills/house-ornament/scripts/start.py"


class WorkshopTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.workspace = Path(tmp.name).resolve()

    def start(self, *args, cwd=None):
        return subprocess.run([sys.executable, START, *args], cwd=cwd or self.workspace,
                              text=True, capture_output=True)

    def test_new_house_uses_shared_tools(self):
        address = "19 Rue de l’École, Sample City"
        result = self.start(address)
        self.assertEqual(result.returncode, 0, result.stderr)
        folder = self.workspace / "houses/19-rue-de-lecole-sample-city"
        self.assertIn(address, (folder / "README.md").read_text())
        for sub in ("Print", "Preview", "References"):
            self.assertEqual(list((folder / sub).iterdir()), [])
        config = json.loads((folder / "ornament.json").read_text())
        self.assertIsNone(config["modifier"])
        self.assertNotIn("sample", config)
        self.assertNotIn("studio", config)
        self.assertTrue((folder / (config["name"] + ".scad")).is_file())
        for filename in ("uv.lock", "pyproject.toml", ".python-version", "scripts"):
            self.assertTrue((ROOT / filename).exists())
            self.assertFalse((folder / filename).exists())
            self.assertFalse((START.parents[1] / "assets" / filename).exists())
        self.assertTrue((ROOT / "scripts/build.py").is_file())
        self.assertFalse((folder / ".venv").exists())

    def test_new_house_prompts_for_scale_evidence(self):
        result = self.start("Lake House")
        self.assertEqual(result.returncode, 0, result.stderr)
        folder = self.workspace / "houses/lake-house"
        guide = (folder / "README.md").read_text()
        for scale in ("1:220", "1:160"):
            self.assertIn(scale, result.stdout)
            self.assertIn(scale, guide)
        self.assertIn("Independent check", guide)
        self.assertIn("5%", guide)
        self.assertNotIn("108 mm default", guide)
        source = (folder / "House.scad").read_text()
        self.assertIn("scale_denominator = 220;", source)
        for field in ("real_span_m", "reference_span"):
            self.assertIn(field, guide)
            self.assertIn(field, source)

    def test_companion_uses_scad_width_once_and_keeps_settings(self):
        self.assertEqual(self.start("Lake House").returncode, 0)
        folder = self.workspace / "houses/lake-house"
        (folder / "ornament.json").write_text(json.dumps({
            "name": "House", "print_by_width_mm": {"68.8": {"wall_loops": 3}}
        }))
        primary = House.load(folder)
        self.assertIsNone(primary.companion("ECHO: suspension = [10, 5, 8]"))
        log = "ECHO: companion_width_mm = 68.8\nECHO: suspension = [10, 5, 8]\n"
        second = primary.companion(log)
        self.assertEqual(second.source, primary.source)
        self.assertEqual(second.prints, primary.prints / "68.8mm")
        self.assertEqual(second.print_settings(68.8), {"wall_loops": "3"})
        self.assertIsNone(second.companion(log))
        explicit = parse_house_args(house_parser("test"), [str(folder), "--width-mm", "65"]).house
        self.assertIsNone(explicit.companion(log))
        for invalid in ("0", "-1", "nan", "inf", "undef"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                primary.companion("ECHO: companion_width_mm = " + invalid)

    def test_alternate_sizes_share_inputs_and_separate_outputs(self):
        self.assertEqual(self.start("Lake House").returncode, 0)
        folder = self.workspace / "houses/lake-house"
        parser = house_parser("Test size selection")
        primary = parse_house_args(parser, [str(folder)]).house
        self.assertIsNone(primary.width_mm)
        self.assertEqual(primary.build, folder / ".build")
        self.assertEqual(primary.preview, folder / "Preview")
        self.assertEqual(primary.prints, folder / "Print")
        for width, label in (("64.80", "64.8mm"), ("108.0", "108mm")):
            size = parse_house_args(parser, [str(folder), "--width-mm", width]).house
            self.assertEqual(size.source, primary.source)
            self.assertEqual(size.width_mm, float(width))
            for field in ("build", "preview", "prints"):
                self.assertEqual(getattr(size, field), getattr(primary, field) / label)
        guide = (folder / "README.md").read_text()
        self.assertIn("all --compare --width-mm 64.8", guide)
        self.assertIn("Print/64.8mm/", guide)

    def test_invalid_widths_fail_before_build(self):
        self.assertEqual(self.start("Lake House").returncode, 0)
        folder = self.workspace / "houses/lake-house"
        for value in ("0", "-3", "nan", "inf", "60%"):
            with self.subTest(value=value), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                parse_house_args(house_parser("Test width validation"), [str(folder), "--width-mm", value])
        self.assertFalse((folder / ".build").exists())

    def test_reference_record_includes_public_listings_and_both_maps(self):
        result = self.start("12 A/B (École) & Main, #3", "--slug", "cottage")
        self.assertEqual(result.returncode, 0, result.stderr)
        guide = (self.workspace / "houses/cottage/README.md").read_text(encoding="utf-8")
        query = "12%20A%2FB%20%28%C3%89cole%29%20%26%20Main%2C%20%233"
        self.assertIn(f"[Google Maps](https://www.google.com/maps/search/?api=1&query={query})", guide)
        self.assertIn("Globe view", guide)
        self.assertIn(f"[Apple Maps](https://maps.apple.com/search?query={query})", guide)
        self.assertIn("Public real estate listings", guide)
        self.assertIn("Redfin", guide)
        self.assertIn("Zillow", guide)

    def test_new_houses_are_siblings_even_from_a_preview_folder(self):
        houses = self.workspace / "houses"
        self.assertEqual(self.start("First").returncode, 0)
        first = houses / "first"
        result = self.start("Second", cwd=first / "Preview")
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.start("Third", cwd=houses)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual({p.name for p in houses.iterdir()}, {"first", "second", "third"})
        self.assertFalse((first / "Preview" / "houses").exists())
        for project in houses.iterdir():
            house = House.load(project)
            self.assertEqual(house.root, project)
            self.assertEqual(house.prints, project / "Print")
            self.assertEqual(house.preview, project / "Preview")
            self.assertEqual(house.build, project / ".build")

    def test_different_settings_in_same_process(self):
        for name in ("A", "B"):
            self.assertEqual(self.start(name).returncode, 0)
        folder = self.workspace / "houses/a"
        (folder / "House.scad").rename(folder / "Cottage.scad")
        (folder / "ornament.json").write_text(json.dumps({
            "name": "Cottage", "sample": "Porch", "modifier": {"density": 50},
            "studio": {"origin": [25, 24]}
        }))
        a = House.load(folder)
        b = House.load(self.workspace / "houses/b")
        self.assertEqual(a.source, folder / "Cottage.scad")
        self.assertEqual(a.modifier, {"density": 50})
        self.assertEqual(b.source, self.workspace / "houses/b/House.scad")
        self.assertEqual((b.sample, b.modifier, b.studio), (None, None, {}))

    def test_invalid_target_creates_no_output(self):
        with self.assertRaises(FileNotFoundError):
            House.load(self.workspace)
        (self.workspace / "ornament.json").write_text('{"name": "../escape"}')
        with self.assertRaises(ValueError):
            House.load(self.workspace)
        self.assertFalse((self.workspace / "Print").exists())

    def test_duplicate_address_preserves_edits(self):
        args = ("20 Sample Street", "--slug", "cottage")
        self.assertEqual(self.start(*args).returncode, 0)
        folder = self.workspace / "houses/cottage"
        source = folder / "House.scad"
        source.write_text("// owner changes")
        screenshot = folder / "References/Google-Satellite-Roof.jpg"
        screenshot.write_bytes(b"saved map view")
        self.assertIn("/References/", (folder / ".gitignore").read_text().splitlines())
        self.assertNotEqual(self.start(*args).returncode, 0)
        self.assertEqual(source.read_text(), "// owner changes")
        self.assertEqual(screenshot.read_bytes(), b"saved map view")

    def test_slug_cannot_escape_parent(self):
        self.assertNotEqual(self.start("Sample", "--slug", "../escape").returncode, 0)
        self.assertFalse((self.workspace / "escape").exists())


if __name__ == "__main__":
    unittest.main()
