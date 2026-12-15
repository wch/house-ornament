"""Keep the P2S process overrides in sync across Studio's desktop and CLI paths."""
import json
from zipfile import ZipFile


def configure_process(process, size_settings):
    """Apply the workshop preset, then the selected house width's overrides."""
    walls_and_infill = dict(wall_loops="2", sparse_infill_density="7%", sparse_infill_pattern="gyroid")
    walls_and_infill.update(size_settings)
    overrides = dict(wall_generator="arachne", enable_support="0", brim_type="no_brim",
                     seam_position="back", outer_wall_speed=["70"] * 3, top_surface_speed=["70"] * 3,
                     **walls_and_infill)
    process.update(overrides, curr_bed_type="Textured PEI Plate")
    # Studio's desktop importer can restore system defaults for unmarked keys
    # even when the CLI slices the literal values. Slot zero is the process.
    process["different_settings_to_system"] = [";".join(sorted(overrides))]
    return walls_and_infill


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
            if actual.get(key) != value:
                raise ValueError(f"{name}: expected {key}={value}, got {actual.get(key)!r}")
    print("Verified Studio overrides and sliced settings", expected)
