"""Load one house's settings and locate all its inputs and outputs."""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field, replace
import json
import math
from pathlib import Path
import re


def parse_print_settings(entries):
    """Validate only the wall and sparse infill options, before creating any outputs."""
    if not isinstance(entries, dict):
        raise ValueError("print_by_width_mm must be an object keyed by width in mm")
    sizes = {}
    for key, options in entries.items():
        label = f"print_by_width_mm[{key!r}]"
        if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", key) or not 0 < float(key) < math.inf:
            raise ValueError(f"{label} needs a positive width in mm")
        width = float(key)
        if width in sizes:
            raise ValueError(f"Duplicate print width {key} mm")
        if not isinstance(options, dict):
            raise ValueError(f"{label} must be an object")
        unknown = options.keys() - {"wall_loops", "infill_percent", "infill_pattern", "infill_direction",
                                    "base_infill_height_mm", "base_infill_percent"}
        if unknown:
            raise ValueError(f"{label} has unknown settings: {sorted(unknown)}")
        settings = {}
        if "wall_loops" in options:
            loops = options["wall_loops"]
            if type(loops) is not int or loops < 1:
                raise ValueError(f"{label}.wall_loops must be a positive integer")
            settings["wall_loops"] = str(loops)
        if "infill_percent" in options:
            percent = options["infill_percent"]
            if type(percent) not in (int, float) or not 0 <= percent <= 100:
                raise ValueError(f"{label}.infill_percent must be a number from 0 to 100")
            settings["sparse_infill_density"] = str(percent).removesuffix(".0") + "%"
        if "infill_pattern" in options:
            pattern = options["infill_pattern"]
            if not isinstance(pattern, str) or not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]*", pattern):
                raise ValueError(f"{label}.infill_pattern must be a Bambu sparse infill identifier")
            pattern = pattern.lower()
            settings["sparse_infill_pattern"] = "zig-zag" if pattern == "rectilinear" else pattern
        if "infill_direction" in options:
            angle = options["infill_direction"]
            if type(angle) not in (int, float) or not 0 <= angle < 180:
                raise ValueError(f"{label}.infill_direction must be in degrees from 0 to below 180")
            settings["infill_direction"] = str(angle).removesuffix(".0")
        lightning = settings.get("sparse_infill_pattern") == "lightning"
        height = options.get("base_infill_height_mm", 3 if lightning else 0)
        density = options.get("base_infill_percent", 20)
        if type(height) not in (int, float) or not 0 <= height < math.inf:
            raise ValueError(f"{label}.base_infill_height_mm must be a finite nonnegative number")
        if type(density) not in (int, float) or not 0 < density < 100:
            raise ValueError(f"{label}.base_infill_percent must be between 0 and 100 exclusive")
        if height:
            settings["base_infill_height_mm"] = height
            settings["base_infill_percent"] = density
        elif "base_infill_percent" in options:
            raise ValueError(f"{label}.base_infill_percent requires a positive base height")
        sizes[width] = settings
    return sizes


@dataclass(frozen=True)
class House:
    root: Path
    name: str
    sample: str | None
    studio: dict
    modifier: dict | None
    width_mm: float | None = None
    print_by_width_mm: dict = field(default_factory=dict)

    def companion(self, output):
        """A primary SCAD export may request a second width from the same real span."""
        if self.width_mm is not None:
            return None
        match = re.search(r"^ECHO: companion_width_mm = (.+)$", output, re.MULTILINE)
        if not match:
            return None
        width = float(match[1])
        if not 0 < width < math.inf:
            raise ValueError("companion_width_mm must be a positive finite width in mm")
        return replace(self, width_mm=width)

    def print_settings(self, measured_width):
        """Use the requested width, or the main STL's width for a primary build."""
        if self.width_mm is not None:
            return self.print_by_width_mm.get(self.width_mm, {})
        # Binary STL coordinates are single precision, even for decimal widths.
        for width, settings in self.print_by_width_mm.items():
            if math.isclose(width, measured_width, rel_tol=1e-7):
                return settings
        return {}

    def output(self, folder):
        path = self.root / folder
        if self.width_mm is None:
            return path
        return path / (str(self.width_mm).removesuffix(".0") + "mm")

    @property
    def build(self):
        return self.output(".build")

    @property
    def prints(self):
        return self.output("Print")

    @property
    def preview(self):
        return self.output("Preview")

    @property
    def source(self):
        return self.root / (self.name + ".scad")

    @classmethod
    def load(cls, directory):
        root = Path(directory).expanduser().resolve()
        settings = json.loads((root / "ornament.json").read_text(encoding="utf-8"))
        if not isinstance(settings, dict) or not settings.get("name"):
            raise ValueError("ornament.json needs a model name")
        name = settings["name"]
        sample = settings.get("sample")
        studio = settings.get("studio", {})
        if not isinstance(studio, dict) or not isinstance(studio.get("views", {}), dict):
            raise ValueError("Expected studio and studio.views to be objects")
        stems = [name, *studio.get("views", {})]
        if sample is not None:
            stems.append(sample)
        for stem in stems:
            if not isinstance(stem, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", stem):
                raise ValueError(f"Invalid filename stem in ornament.json: {stem!r}")
        if sample and sample.casefold() == name.casefold():
            raise ValueError("Use distinct names for the house and test piece")
        house = cls(root, name, sample, studio, settings.get("modifier"),
                    print_by_width_mm=parse_print_settings(settings.get("print_by_width_mm", {})))
        if not house.source.is_file():
            raise ValueError(f"Missing OpenSCAD source {house.source}")
        return house


def house_argument(directory):
    try:
        return House.load(directory)
    except (ValueError, OSError) as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc


def house_parser(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("house", type=house_argument, help="House directory containing ornament.json")
    parser.add_argument("--width-mm", type=float, help="Build a separate size from the model's width_mm parameter")
    return parser


def parse_house_args(parser, argv=None):
    """Select the same source and output paths for the builder and renderer."""
    args = parser.parse_args(argv)
    width = args.width_mm
    if width is not None:
        if not math.isfinite(width) or width <= 0:
            parser.error("--width-mm must be a positive finite number")
        args.house = replace(args.house, width_mm=width)
    return args
