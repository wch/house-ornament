"""Exercise size selection and Studio's saved project metadata without a slicer."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from scripts.ornament import House, house_parser, parse_house_args
from scripts.print_settings import check_print_settings, configure_process


class PrintSettingsTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "House.scad").touch()
        self.config = self.root / "ornament.json"
        self.config.write_text(json.dumps({"name": "House", "print_by_width_mm": {
            "75": {"wall_loops": 4, "infill_percent": 15, "infill_pattern": "Lightning"},
            "64.80": {"infill_percent": 12.5},
        }}))

    def test_selects_per_size_and_marks_desktop_overrides(self):
        for args, measured, loops, density, pattern in (
            (["--width-mm", "75.00"], 75, "4", "15%", "lightning"),
            ([], 108, "2", "7%", "gyroid"),
            ([], 64.800003, "2", "12.5%", "gyroid"),
            (["--width-mm", "64.8"], 64.8, "2", "12.5%", "gyroid"),
            (["--width-mm", "75.01"], 75.01, "2", "7%", "gyroid"),
        ):
            with self.subTest(args=args, measured=measured):
                house = parse_house_args(house_parser("test"), [str(self.root), *args]).house
                process = {"layer_height": "0.12", "sparse_infill_pattern": "gyroid"}
                expected = configure_process(process, house.print_settings(measured))
                self.assertEqual(expected, dict(wall_loops=loops, sparse_infill_density=density,
                                                sparse_infill_pattern=pattern))
                self.assertEqual(process["layer_height"], "0.12")
                self.assertEqual(process["wall_generator"], "arachne")
                marked = process["different_settings_to_system"][0].split(";")
                for key, value in expected.items():
                    self.assertEqual(process[key], value)
                    self.assertIn(key, marked)

    def test_legacy_house_uses_defaults(self):
        self.config.write_text('{"name":"House"}')
        settings = House.load(self.root).print_settings(75)
        self.assertEqual(configure_process({}, settings), dict(
            wall_loops="2", sparse_infill_density="7%", sparse_infill_pattern="gyroid"))

    def test_bad_widths_and_options_fail_before_build(self):
        for sizes in ([], {"-3": {}}, {"0": {}}, {"nan": {}}, {"75mm": {}},
                      {"75": {}, "75.0": {}}, {"75": []}, {"75": {"walls": 4}},
                      *({"75": {"wall_loops": v}} for v in (False, 0, 1.5, "4")),
                      *({"75": {"infill_percent": v}} for v in (True, "15%", -1, 101, float("nan"))),
                      *({"75": {"infill_pattern": v}} for v in (None, "", "x;y"))):
            with self.subTest(sizes=sizes), self.assertRaises(ValueError):
                self.config.write_text(json.dumps({"name": "House", "print_by_width_mm": sizes}))
                House.load(self.root)
        self.assertFalse((self.root / ".build").exists())

    def test_checks_both_project_overrides_and_toolpaths(self):
        project = self.root / "House.3mf"
        gcode = self.root / "plate_1.gcode"
        process = {}
        expected = configure_process(process, House.load(self.root).print_settings(75))

        def save(settings):
            with ZipFile(project, "w") as archive:
                archive.writestr("Metadata/project_settings.config", json.dumps(settings))

        header = "".join(f"; {k} = {v}\n" for k, v in expected.items()) + "; CONFIG_BLOCK_END\n"
        gcode.write_text(header)
        # The old project sliced correctly, but desktop Studio restored its system preset.
        save(dict(process, different_settings_to_system=["", "", ""]))
        with self.assertRaisesRegex(ValueError, "missing Studio process overrides"):
            check_print_settings(project, gcode, expected)
        save(dict(process, sparse_infill_pattern="gyroid"))
        with self.assertRaisesRegex(ValueError, "House.3mf.*gyroid"):
            check_print_settings(project, gcode, expected)
        save(process)
        with redirect_stdout(io.StringIO()):
            check_print_settings(project, gcode, expected)
        gcode.write_text(header.replace("lightning", "gyroid"))
        with self.assertRaisesRegex(ValueError, "plate_1.gcode.*gyroid"):
            check_print_settings(project, gcode, expected)
