"""Load one house's settings and locate all its inputs and outputs."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import re


@dataclass(frozen=True)
class House:
    root: Path
    name: str
    sample: str | None
    studio: dict
    modifier: dict | None

    @property
    def build(self):
        return self.root / ".build"

    @property
    def prints(self):
        return self.root / "Print"

    @property
    def preview(self):
        return self.root / "Preview"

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
