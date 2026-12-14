"""Build the OpenSCAD meshes, P2S projects and studio previews. Never sends a print."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from balance import add_modifier, check_modifier
from checks import check_mesh, check_slice
from ornament import House, house_parser, parse_house_args

RENDER = Path(__file__).resolve().with_name("render.py")
SCAD = os.getenv("OPENSCAD") or shutil.which("openscad") or "/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD"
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
        mesh = check_mesh(dest, suspension, opening)
        if width is not None and name == self.house.name and abs(mesh.extents[0] - width) > .01:
            raise ValueError(f"Requested {width} mm but the mesh spans {mesh.extents[0]:.3f} mm. "
                             "Check width_mm and the outermost geometry in the SCAD source.")
        if not draft:
            shutil.copyfile(dest, self.house.prints / dest.name)
        return mesh, suspension

    def presets(self):
        machine = profile("machine", "Bambu Lab P2S 0.4 nozzle")
        process = profile("process", "0.12mm High Quality @BBL P2S")
        filament = profile("filament", "Bambu PLA Basic @BBL P2S")
        process.update(wall_generator="arachne", wall_loops="2", sparse_infill_density="7%",
                       sparse_infill_pattern="gyroid", enable_support="0", brim_type="no_brim",
                       seam_position="back", curr_bed_type="Textured PEI Plate",
                       outer_wall_speed=["70"] * 3, top_surface_speed=["70"] * 3)
        for kind, data in (("machine", machine), ("process", process), ("filament", filament)):
            (self.house.build / (kind + ".json")).write_text(json.dumps(data, indent=2))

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

    def export_project(self, name, mesh, suspension, compare):
        """Export a clean 3MF, insert the local infill setting and re-slice the project."""
        folder = self.house.build / name
        filename = name + "-P2S.3mf"
        base = folder / filename
        presets = self.house.build
        self.bambu(folder, "--load-settings", f"{presets / 'machine.json'};{presets / 'process.json'}",
                   "--load-filaments", presets / "filament.json", "--orient", "0", "--arrange", "1",
                   "--export-3mf", filename, self.house.prints / (name + ".stl"))
        final = folder / "checked" / filename
        final.parent.mkdir(exist_ok=True)
        if suspension is None or not self.house.modifier:
            shutil.copyfile(base, final)
        else:
            if compare:
                print("Uniform infill comparison")
                self.slice_project(base, folder / "uniform", mesh, suspension)
            add_modifier(base, final, mesh.extents[0], **self.house.modifier)
            # Re-export into the scratch folder to see how Studio parsed the settings.
            review = folder / "roundtrip"
            self.bambu(review, "--export-3mf", filename, final)
            check_modifier(final, review / filename)
        self.slice_project(final, folder / "sliced", mesh, suspension)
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
                self.presets()
                for name, (mesh, suspension) in meshes.items():
                    self.export_project(name, mesh, suspension, compare)
        if task in ("render", "all"):
            self.render()
        print("Done. Project folder", house.root)


def main():
    parser = house_parser(__doc__)
    parser.add_argument("task", choices=("draft", "meshes", "projects", "render", "all"))
    parser.add_argument("--compare", action="store_true", help="Also slice with uniform infill")
    args = parse_house_args(parser)
    Builder(args.house).build(args.task, args.compare)


if __name__ == "__main__":
    main()
