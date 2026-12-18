"""Run with the locked build environment for geometry and modifier tests."""
from contextlib import redirect_stdout
from importlib.util import find_spec
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

WITH_MESH = all(find_spec(name) for name in ("manifold3d", "trimesh", "numpy"))
if WITH_MESH:
    import numpy as np
    import trimesh
    from scripts.roof import roof_regions, roof_volume, crop_regions, check_ribs
    from scripts.balance import check_modifier


@unittest.skipUnless(WITH_MESH, "Run uv run --locked python -m unittest discover -s tests")
class RoofTest(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        # Two opposing pitches with an X ridge, plus a smaller Y ridge.
        self.roof = trimesh.Trimesh(
            vertices=[[0, 0, 10], [30, 0, 10], [30, 10, 14], [0, 10, 14],
                      [30, 20, 10], [0, 20, 10], [40, 0, 15], [40, 20, 15]],
            faces=[[0, 1, 2], [0, 2, 3], [3, 2, 4], [3, 4, 5], [1, 6, 7], [1, 7, 4]],
            process=False)

    def regions(self):
        with redirect_stdout(io.StringIO()):
            return roof_regions(self.roof)

    def test_cross_gables_and_cropped_sample(self):
        regions = self.regions()
        self.assertEqual(list(regions), [90, 0])
        self.assertAlmostEqual(regions[90].area(), 600)
        self.assertAlmostEqual(regions[0].area(), 200)
        block, center = roof_volume(regions[0], 15, 3)
        self.assertTrue(block.is_volume)
        np.testing.assert_allclose(block.bounds + center, [[30, 0, 3], [40, 20, 15]])
        crop = trimesh.creation.box([6, 10, 10]).apply_translation([35, 8, 5])
        sample = crop_regions(regions, crop)
        self.assertEqual(list(sample), [0])
        np.testing.assert_allclose(sample[0].bounds(), [32, 3, 38, 13])

    def test_oblique_roofs_and_small_details(self):
        self.roof.apply_transform(trimesh.transformations.rotation_matrix(
            np.radians(32), [0, 0, 1]))
        self.assertEqual(list(self.regions()), [122, 32])
        self.roof.apply_scale(.1)
        self.assertFalse(self.regions())
        self.roof = trimesh.creation.box([20, 30, 10])
        self.assertFalse(self.regions())

    def test_measure_each_wing_in_plate_coordinates(self):
        path = self.root / "plate.gcode"
        path.write_text("; Z_HEIGHT: 8\nG1 X111 Y102\n; FEATURE: Sparse infill\n"
                        "G1 X111 Y118 E1\nG1 X131 Y110\nG1 X139 Y110 E1\n")
        with redirect_stdout(io.StringIO()) as output:
            check_ribs(path, [100, 100], self.regions(), 0)
        self.assertIn("90°: 1/1", output.getvalue())
        self.assertIn("0°: 1/1", output.getvalue())

    def test_lost_direction_detected_after_reexport(self):
        def project(name, direction):
            path = self.root / name
            with ZipFile(path, "w") as z:
                z.writestr("Metadata/model_settings.config",
                           '<config><object><part subtype="modifier_part">'
                           '<metadata key="name" value="Roof"/>'
                           f'<metadata key="infill_direction" value="{direction}"/>'
                           '</part></object></config>')
            return path

        with self.assertRaisesRegex(ValueError, "changed modifier"):
            check_modifier(project("before.3mf", 0), project("after.3mf", 90))
