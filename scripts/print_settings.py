"""Keep the P2S process overrides in sync across Studio's desktop and CLI paths."""
import json
import xml.etree.ElementTree as ET
from zipfile import ZipFile


ALIGNED = "alignedrectilinear"


def configure_process(process, size_settings, roof_direction=90):
    """Apply the workshop preset, then the selected house width's overrides."""
    pattern = size_settings.get("sparse_infill_pattern", ALIGNED)
    density = "6%" if pattern == ALIGNED else "7%"
    walls_and_infill = dict(wall_loops=size_settings.get("wall_loops", "2"),
                            sparse_infill_density=size_settings.get("sparse_infill_density", density),
                            sparse_infill_pattern=pattern)
    if pattern == ALIGNED:
        walls_and_infill.update(infill_direction=str(roof_direction), sparse_infill_line_width="0.38",
                                internal_solid_infill_line_width="0.5", vertical_shell_speed=["50"] * 3,
                                sparse_infill_anchor="1.5", sparse_infill_anchor_max="1.5")
    if "infill_direction" in size_settings:
        walls_and_infill["infill_direction"] = size_settings["infill_direction"]
    overrides = dict(wall_generator="arachne", enable_support="0", brim_type="no_brim",
                     seam_position="back", outer_wall_speed=["70"] * 3, top_surface_speed=["70"] * 3,
                     **walls_and_infill)
    process.update(overrides, curr_bed_type="Textured PEI Plate")
    # Studio's desktop importer can restore system defaults for unmarked keys
    # even when the CLI slices the literal values. Slot zero is the process.
    process["different_settings_to_system"] = [";".join(sorted(overrides))]
    return walls_and_infill


def base_modifier(size_settings, extents, project):
    """Studio centers mesh vertices, but the component can have a translation."""
    height = size_settings.get("base_infill_height_mm")
    if not height:
        return None
    x, y, z = (float(length) / 2 for length in extents)
    if height >= 2 * z:
        raise ValueError("Base infill height must be below the top of the model")
    with ZipFile(project) as archive:
        model = ET.fromstring(archive.read("3D/3dmodel.model"))
    [component] = model.findall(".//{*}component")
    transform = list(map(float, component.get("transform", "1 0 0 0 1 0 0 0 1 0 0 0").split()))
    if transform[:9] != [1, 0, 0, 0, 1, 0, 0, 0, 1]:
        raise ValueError("Base infill requires an upright unscaled STL")
    cx, cy, cz = transform[9:]
    return dict(low=[cx - x, cy - y, cz - z], high=[cx + x, cy + y, cz - z + height],
                density=size_settings["base_infill_percent"], pattern="gyroid",
                label="Gyroid base")


def check_base_transition(gcode, settings):
    """Measure sparse filament on either side of the modifier in relative-E G-code."""
    height = settings["base_infill_height_mm"]
    below = above = None
    z = previous = filament = 0.
    sparse = False
    with gcode.open() as lines:
        for line in lines:
            if line.startswith("; Z_HEIGHT:"):
                if z:
                    # Studio intersects the modifier at each layer's midpoint.
                    if (previous + z) / 2 > height:
                        above = (z, filament)
                        break
                    below = (z, filament)
                previous, z = z, float(line.split(":")[1])
                sparse, filament = False, 0.
            elif line.startswith("; FEATURE:"):
                sparse = line.strip() == "; FEATURE: Sparse infill"
            elif sparse and line.startswith("G1 ") and (" X" in line or " Y" in line):
                for field in line.partition(";")[0].split()[1:]:
                    if field.startswith("E"):
                        filament += max(0., float(field[1:]))
    if not below or not above or not below[1]:
        raise ValueError("No sparse base transition found. Check base height and bottom shell.")
    print(f"Sparse filament at Z={below[0]} and {above[0]} mm: {below[1]:.2f} → {above[1]:.2f} mm")
    if settings.get("sparse_infill_pattern") == "lightning" and below[1] <= above[1]:
        raise ValueError("No drop in sparse extrusion above the Gyroid base. Check modifier placement.")


def check_print_settings(project, gcode, expected):
    """Reject lost overrides and silent pattern substitutions before delivery."""
    with ZipFile(project) as archive:
        saved = json.loads(archive.read("Metadata/project_settings.config"))
    groups = saved.get("different_settings_to_system")
    marked = set(groups[0].split(";")) if groups else set()
    missing = expected.keys() - marked
    if missing:
        raise ValueError(f"{project.name} is missing Studio process overrides: {sorted(missing)}")

    sliced = {}
    with gcode.open() as lines:
        for line in lines:
            if line.startswith("; CONFIG_BLOCK_END"):
                break
            key, _, value = line.removeprefix("; ").partition(" = ")
            if key in expected:
                sliced[key] = value.strip()
    for name, actual in ((project.name, saved), (gcode.name, sliced)):
        for key, value in expected.items():
            # Studio collapses identical speed slots to one value in the G-code.
            wanted = value[0] if actual is sliced and isinstance(value, list) else value
            if actual.get(key) != wanted:
                raise ValueError(f"{name}: expected {key}={wanted}, got {actual.get(key)!r}")
    print("Verified Studio overrides and sliced settings", expected)
