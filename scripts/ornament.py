"""Load one house's settings and locate all its inputs and outputs."""
from __future__ import annotations

import argparse
from dataclasses import dataclass, replace
import json
import math
from pathlib import Path
import re


@dataclass(frozen=True)
class House:
    root: Path
    name: str
    sample: str | None
    studio: dict
    modifier: dict | None
    width_mm: float | None = None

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
        house = cls(root, name, sample, studio, settings.get("modifier"))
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
