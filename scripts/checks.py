"""Geometry checks for the house and full-scale porch sample, plus P2S path analysis."""
import math

import manifold3d as md
import numpy as np
import trimesh


def check_mesh(path, suspension=None, opening=None):
    mesh = trimesh.load_mesh(path)
    if (not mesh.is_volume or mesh.body_count != 1 or not mesh.nondegenerate_faces().all()
            or not np.isclose(mesh.bounds[0, 2], 0)):
        raise ValueError(f"{path} must be a single watertight solid on Z=0 with no degenerate faces")
    print(f"{path.name} has {len(mesh.faces):,} triangles, dimensions {mesh.extents.round(3)} mm")
    solid = md.Manifold(md.Mesh(mesh.vertices.astype('float32'), mesh.faces.astype('uint32')))
    if solid.status() != md.Error.NoError:
        raise ValueError(f"Manifold import failed, {solid.status()}")
    if suspension is not None:
        # Pass a virtual pin front to back through the straight part of the bore.
        x, y, apex = suspension
        pin = md.Manifold.cylinder(2.5*opening, .48*opening, quality=64, center=True)
        pin = pin.rotate((90, 0, 0)).translate((x, y, apex - .7*opening))
        if not (solid ^ pin).is_empty():
            raise ValueError("Cord passage is blocked")
        print(f"Clear through the hanger with a {opening*.96:.2f} mm test pin")

    # Inspect successive mid-layer sections, including the thicker first layer.
    last = solid.slice(.1)
    overhangs = []
    for z in np.arange(.26, mesh.bounds[1, 2], .12):
        section = solid.slice(z)
        for island in section.decompose():
            if island.area() > .002 and (island ^ last).area() < .001:
                raise ValueError(f"Floating island near Z={z:.2f}, bounds {island.bounds()}")
        for region in (section - last.offset(.30)).decompose():
            if region.area() > 1:
                overhangs.append(round(float(z), 2))
        last = section
    print("Check bridging around these heights (mm)", sorted(set(overhangs)))
    return mesh


def extrusion_center(gcode, bbox, mesh):
    """Estimate the center of deposited material in OpenSCAD coordinates.

    The P2S project has one stationary, unrotated object. Extrusion is relative,
    XY is absolute, and filament is homogeneous. Ignore travel and priming.
    """
    origin = np.array([bbox[k] for k in ("x", "y", "z")]) - mesh.bounds[0]
    size = [bbox[k] for k in ("width", "depth", "height")]
    if not np.allclose(size, mesh.extents, atol=.001):
        raise ValueError("Unexpected rotation or scale in the Bambu project")
    x = y = z = previous_z = 0.
    relative = skip = printing = False
    total = mx = my = mz = 0.
    expected = 0.
    with gcode.open() as lines:
        for line in lines:
            if line.startswith("; total filament length [mm]"):
                expected = float(line.split(":")[1])
            elif line.startswith("; use_relative_e_distances ="):
                relative = line.strip().endswith("= 1")
            elif line.startswith("; FEATURE:"):
                printing = line.split(":", 1)[1].strip() != "Custom"
            elif line.startswith("; Z_HEIGHT:"):
                previous_z, z = z, float(line.split(":")[1])
            elif line.startswith("; SKIPPABLE_START"):
                skip = True
            elif line.startswith("; SKIPPABLE_END"):
                skip = False
            elif line.startswith(("G0 ", "G1 ", "G2 ", "G3 ")) and z and not skip:
                fields = {s[0]: float(s[1:]) for s in line.split(";")[0].split()[1:]
                          if s[0] in "XYE"}
                xx, yy = fields.get("X", x), fields.get("Y", y)
                e = fields.get("E", 0.)
                if printing and e > 0 and (xx != x or yy != y):
                    if line.startswith(("G2 ", "G3 ")):
                        raise ValueError("Disable arc fitting to analyze linear extrusion paths")
                    total += e
                    mx += (x + xx) * .5 * e
                    my += (y + yy) * .5 * e
                    mz += (z + previous_z) * .5 * e
                x, y = xx, yy
    if not relative or not total or abs(total - expected) > .001 * expected:
        raise ValueError(f"Unexpected extrusion mode or length, {total} vs {expected} mm")
    return np.array([mx, my, mz]) / total - origin


def check_slice(folder, result, mesh, suspension=None):
    [plate] = result["sliced_plates"]
    [obj] = plate["objects"]
    if result["return_code"] or plate["warning_message"]:
        raise ValueError(f"Slice failed or has warnings, {result['error_string']} {plate['warning_message']}")
    if obj["triangle_count"] != len(mesh.faces):
        raise ValueError("Unexpected change to printable triangles")
    [filament] = plate["filaments"]
    minutes = round(plate["total_predication"] / 60)
    print(f"Slice verified, {filament['total_used_g']:.2f} g, {minutes//60} h {minutes%60} min")
    if suspension is not None:
        center = extrusion_center(folder / "plate_1.gcode", obj["bbox"], mesh)
        offset = np.linalg.norm(center[:2] - suspension[:2])
        tilt = math.degrees(math.atan2(offset, suspension[2] - center[2]))
        print(f"Estimated center {center.round(3)} mm vs hanger {suspension} mm")
        print(f"Horizontal offset {offset:.3f} mm, idealized tilt {tilt:.2f} degrees")
        if offset > .5:
            print("Check hanger position and balance in ornament.json before a batch print.")
