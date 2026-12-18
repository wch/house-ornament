"""Build the OpenSCAD meshes, P2S projects and studio previews. Never sends a print."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from balance import add_modifier, add_part, check_modifier
from checks import check_mesh, check_slice
from openscad import openscad_executable, startup_issue
from ornament import House, house_parser, parse_house_args
from print_settings import ALIGNED, base_modifier, check_base_transition, check_print_settings, configure_process
from roof import check_ribs, crop_regions, roof_regions, roof_volume

RENDER = Path(__file__).resolve().with_name("render.py")
SCAD = openscad_executable()
BAMBU = Path(os.getenv("BAMBU_STUDIO", "/Applications/BambuStudio.app/Contents/MacOS/BambuStudio"))
PROFILES = Path(os.getenv("BAMBU_PROFILES", BAMBU.parent.parent / "Resources/profiles/BBL"))


def profile(kind, name):
    """Flatten the installed BBL profile, including its stock machine code."""
    path = PROFILES / kind / (name + ".json")
    data = json.loads(path.read_text())
    parent = data.pop("inherits", None)
    settings = profile(kind, parent) if parent else {}
    for include in data.pop("include", []):
        settings.update(profile(kind, include))
    settings.update(data)
    return settings


class Builder:
    def __init__(self, house: House):
        self.house = house
        self.companion = None

    def run(self, command, log):
        print("Running", " ".join(map(str, command)), flush=True)
        result = subprocess.run(command, cwd=self.house.root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, errors="replace")
        log.write_text(result.stdout)
        if result.returncode:
            raise RuntimeError(f"Command failed ({result.returncode}), see {log}\n{result.stdout[-1500:]}")
        for line in result.stdout.splitlines():
            if "[error]" in line.lower() or "USDZ verified" in line:
                print(line)
        return result.stdout

    def export_mesh(self, name, draft=False):
        """Read the actual hanging point from OpenSCAD to keep the checks in sync."""
        dest = self.house.build / (name + ".stl")
        porch = "true" if name == self.house.sample else "false"
        width = self.house.width_mm
        size = [] if width is None else ["-D", f"width_mm={width}"]
        output = self.run([SCAD, "--backend", "Manifold", "--export-format", "binstl", "-o", dest,
                           "-D", "porch_test=" + porch, *size, self.house.source], dest.with_suffix(".log"))
        match = re.search(r"ECHO: suspension = (\[.*?\]), opening = ([\d.]+)", output)
        suspension, opening = (json.loads(match[1]), float(match[2])) if match else (None, None)
        if name == self.house.name:
            self.companion = self.house.companion(output)
        mesh = check_mesh(dest, suspension, opening)
        if width is not None and name == self.house.name and abs(mesh.extents[0] - width) > .01:
            raise ValueError(f"Requested {width} mm but the mesh spans {mesh.extents[0]:.3f} mm. "
                             "Check width_mm and the outermost geometry in the SCAD source.")
        if not draft:
            shutil.copyfile(dest, self.house.prints / dest.name)
        return mesh, suspension

    def presets(self, size_settings, direction):
        machine = profile("machine", "Bambu Lab P2S 0.4 nozzle")
        process = profile("process", "0.12mm High Quality @BBL P2S")
        filament = profile("filament", "Bambu PLA Basic @BBL P2S")
        expected = configure_process(process, size_settings, direction)
        for kind, data in (("machine", machine), ("process", process), ("filament", filament)):
            (self.house.build / (kind + ".json")).write_text(json.dumps(data, indent=2))
        return expected

    def bambu(self, folder, *args):
        folder.mkdir(parents=True, exist_ok=True)
        self.run([BAMBU, "--datadir", self.house.build / "bambu", "--outputdir", folder, *args],
                 folder / "bambu.log")
        result = json.loads((folder / "result.json").read_text())
        if result["return_code"]:
            raise RuntimeError(result["error_string"])
        return result

    def slice_project(self, project, folder, mesh, suspension):
        result = self.bambu(folder, "--slice", "1", project)
        check_slice(folder, result, mesh, suspension)
        return result["sliced_plates"][0]["objects"][0]["bbox"]

    def export_project(self, name, mesh, suspension, compare, expected, size_settings, regions):
        """Export a clean 3MF, insert the local infill setting and re-slice the project."""
        folder = self.house.build / name
        filename = name + "-P2S.3mf"
        base = folder / filename
        presets = self.house.build
        self.bambu(folder, "--load-settings", f"{presets / 'machine.json'};{presets / 'process.json'}",
                   "--load-filaments", presets / "filament.json", "--orient", "0", "--arrange", "1",
                   "--allow-rotations=0", "--export-3mf", filename, self.house.prints / (name + ".stl"))
        final = folder / "checked" / filename
        final.parent.mkdir(exist_ok=True)
        bottom = base_modifier(size_settings, mesh.extents, base)
        balance = self.house.modifier if suspension is not None else None
        if name == self.house.sample:
            regions = crop_regions(regions, mesh)
        secondary = {a: plan for a, plan in regions.items() if str(a) != expected.get("infill_direction")}
        if not (bottom or balance or secondary):
            shutil.copyfile(base, final)
        else:
            if compare:
                print("Uniform infill comparison")
                self.slice_project(base, folder / "uniform", mesh, suspension)
            for angle, plan in secondary.items():
                block, center = roof_volume(plan, mesh.extents[2], size_settings.get("base_infill_height_mm", 0))
                target = folder / f"roof-{angle}.3mf"
                add_part(base, target, block, center, f"Roof ribs {angle} deg", {"infill_direction": str(angle)})
                base = target
            if balance:
                target = folder / "balanced.3mf" if bottom else final
                add_modifier(base, target, mesh.extents[0], **balance)
                base = target
            if bottom:
                add_modifier(base, final, mesh.extents[0], **bottom)
            elif not balance:
                shutil.copyfile(base, final)
            # Re-export into the scratch folder to see how Studio parsed the settings.
            review = folder / "roundtrip"
            self.bambu(review, "--export-3mf", filename, final)
            check_modifier(final, review / filename)
        bbox = self.slice_project(final, folder / "sliced", mesh, suspension)
        gcode = folder / "sliced/plate_1.gcode"
        check_print_settings(final, gcode, expected)
        if bottom:
            check_base_transition(gcode, size_settings)
        if regions:
            origin = [bbox[k] for k in ("x", "y")] - mesh.bounds[0, :2]
            check_ribs(gcode, origin, regions, size_settings.get("base_infill_height_mm", 0))
        shutil.copyfile(final, self.house.prints / filename)

    def render(self, draft=False):
        command = [sys.executable, RENDER, self.house.root]
        if self.house.width_mm is not None:
            command.extend(["--width-mm", str(self.house.width_mm)])
        if draft:
            command.extend(["--draft", "--staged"])
        self.run(command, self.house.build / ("draft.log" if draft else "render.log"))

    def build(self, task, compare=False):
        house = self.house
        house.build.mkdir(parents=True, exist_ok=True)
        if task == "draft":
            self.export_mesh(house.name, draft=True)
            self.render(draft=True)
            print("Draft views in", house.build / "draft")
            return
        if task != "render":
            house.prints.mkdir(parents=True, exist_ok=True)
            meshes = {name: self.export_mesh(name) for name in (house.name, house.sample) if name}
            if task in ("projects", "all"):
                # A cropped sample shares the full house's print settings.
                main = meshes[house.name][0]
                settings = house.print_settings(main.extents[0])
                regions = {}
                if settings.get("sparse_infill_pattern", ALIGNED) == ALIGNED and "infill_direction" not in settings:
                    regions = roof_regions(main)
                direction = next(iter(regions), 90)
                expected = self.presets(settings, direction)
                for name, (mesh, suspension) in meshes.items():
                    self.export_project(name, mesh, suspension, compare, expected, settings, regions)
        if task in ("render", "all"):
            self.render()
        print("Done. Project folder", house.root)


def main():
    parser = house_parser(__doc__)
    parser.add_argument("task", choices=("draft", "meshes", "projects", "render", "all"))
    parser.add_argument("--compare", action="store_true", help="Also slice with uniform infill")
    args = parse_house_args(parser)
    if args.task != "render":
        issue = startup_issue(SCAD, args.house.root)
        if issue:
            parser.exit(1, f"{issue}\n")
    primary = Builder(args.house)
    primary.build(args.task, args.compare)
    if primary.companion is not None:
        print(f"Building second size at {primary.companion.width_mm:g} mm")
        Builder(primary.companion).build(args.task, args.compare)


if __name__ == "__main__":
    main()
