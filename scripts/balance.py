"""Add a Bambu Studio infill modifier, preserving the printable surface and settings."""
from pathlib import Path
from uuid import uuid4
from zipfile import ZipFile
import xml.etree.ElementTree as ET

import numpy as np
import trimesh

CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
PRODUCTION = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
ET.register_namespace("", CORE)
ET.register_namespace("p", PRODUCTION)
ET.register_namespace("BambuStudio", "http://schemas.bambulab.com/package/2021")


def add_modifier(source: Path, target: Path, width, *, low, high, density, pattern="cubic",
                 label="Hanging balance", reference_width=None):
    """Extend the one-object 3MF that Bambu Studio exports from a single STL."""
    scale = width / reference_width if reference_width else 1
    bounds = np.array([low, high], dtype=float) * scale
    if bounds.shape != (2, 3) or not np.all(bounds[1] > bounds[0]) or not 0 < density < 100:
        raise ValueError("Expected two ordered XYZ corners and a density between 0 and 100")
    # Bambu Studio uses zig-zag as the stored key for the Rectilinear label.
    if pattern.lower() == "rectilinear":
        pattern = "zig-zag"
    block = trimesh.creation.box(extents=bounds[1] - bounds[0])
    add_part(source, target, block, bounds.mean(axis=0), label, {
        "sparse_infill_density": str(density).removesuffix(".0") + "%",
        "sparse_infill_pattern": pattern,
    })


def add_part(source, target, block, center, label, overrides):
    """Append a nonprinting volume in the same object coordinates as the STL."""
    shift = np.eye(4)
    shift[:3, 3] = center

    main = "3D/3dmodel.model"
    settings = "Metadata/model_settings.config"
    with ZipFile(source) as src:
        model = ET.fromstring(src.read(main))
        config = ET.fromstring(src.read(settings))
        [components] = model.findall(".//{*}components")
        component = components[0]
        [obj] = config.findall("object")
        [part] = obj.findall("part[@subtype='normal_part']")
        path = component.attrib[f"{{{PRODUCTION}}}path"]
        meshfile = path.lstrip("/")
        resource = ET.fromstring(src.read(meshfile))
        [resources] = resource.findall("{*}resources")
        body = resources[0]
        if part.get("id") != body.get("id") or component.get("objectid") != body.get("id"):
            raise ValueError("Expected one Bambu Studio STL part")
        number = str(max(int(node.get("id")) for node in [obj, *resources]) + 1)
        # A component transform uses four rows of three. The settings matrix
        # represents the same transform as a row-major 4x4 with translation last.
        ET.SubElement(components, "component", {
            f"{{{PRODUCTION}}}path": path, "objectid": number,
            f"{{{PRODUCTION}}}UUID": str(uuid4()),
            "transform": " ".join(map(str, shift.T[:, :3].flat)),
        })
        modifier = ET.SubElement(resources, "object", {
            "id": number, f"{{{PRODUCTION}}}UUID": str(uuid4()), "type": "model",
        })
        mesh = ET.SubElement(modifier, "mesh")
        vertices = ET.SubElement(mesh, "vertices")
        triangles = ET.SubElement(mesh, "triangles")
        for v in block.vertices:
            ET.SubElement(vertices, "vertex", dict(zip("xyz", map(str, v))))
        for face in block.faces:
            ET.SubElement(triangles, "triangle", dict(zip(("v1", "v2", "v3"), map(str, face))))

        part = ET.SubElement(obj, "part", {
            "id": number, "subtype": "modifier_part", "uuid": str(uuid4())
        })
        for key, value in {
            "name": label,
            "matrix": " ".join(map(str, shift.flat)),
            **overrides,
        }.items():
            ET.SubElement(part, "metadata", key=key, value=value)
        ET.SubElement(part, "mesh_stat", face_count=str(len(block.faces)), edges_fixed="0",
                      degenerate_facets="0", facets_removed="0", facets_reversed="0",
                      backwards_edges="0")
        modified = {main: model, meshfile: resource, settings: config}
        with ZipFile(target, "w") as out:
            for item in src.infolist():
                if item.filename in modified:
                    data = ET.tostring(modified[item.filename], encoding="UTF-8", xml_declaration=True)
                else:
                    data = src.read(item)
                out.writestr(item, data)


def check_modifier(original: Path, reexported: Path):
    """A successful slice alone does not report substitutions on a modifier."""
    def infill(path):
        with ZipFile(path) as archive:
            config = ET.fromstring(archive.read("Metadata/model_settings.config"))
        regions = []
        for part in config.findall("./object/part[@subtype='modifier_part']"):
            settings = {item.get("key"): item.get("value") for item in part.findall("metadata")}
            keys = ("name", "sparse_infill_density", "sparse_infill_pattern", "infill_direction")
            regions.append(tuple(settings.get(key, "") for key in keys))
        return sorted(regions)

    requested, retained = infill(original), infill(reexported)
    if not requested or requested != retained:
        raise ValueError(f"Bambu Studio changed modifier infill from {requested} to {retained}")
    print("Modifier infill retained on re-export", *retained)
