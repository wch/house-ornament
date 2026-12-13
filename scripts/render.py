"""Render the exported ornament mesh with Blender's Python module (bpy)."""
import argparse
from math import cos, radians, sin
from ornament import house_argument

import bpy
from mathutils import Vector


def auto_views(obj, main_view):
    """Frame the projected bounding box at each angle with room for shadows."""
    x, y, z = obj.dimensions
    views = {}
    for name, azimuth, elevation in (
        (main_view, 22, 19), ("Front", 0, 4), ("Back", 161, 16),
        ("Left", -76, 12), ("Right", 76, 12),
    ):
        a, b = radians(azimuth), radians(elevation)
        wide = abs(x*cos(a)) + abs(y*sin(a))
        tall = (abs(x*sin(a)) + abs(y*cos(a)))*sin(b) + z*cos(b)
        size = 1.13 * max(wide, tall*1.5)
        views[name] = (azimuth, elevation, size, (0, 0, z/2), 1800, 1200)
    return views


def material(name, rgb, roughness, bevel=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Specular IOR Level"].default_value = .22
    if bevel:
        # A shader softens highlights without changing the triangles.
        node = mat.node_tree.nodes.new("ShaderNodeBevel")
        node.inputs["Radius"].default_value = bevel
        node.samples = 4
        mat.node_tree.links.new(node.outputs[0], shader.inputs["Normal"])
    return mat


def orient(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def light(name, location, size, power, color):
    bpy.ops.object.light_add(type="AREA", location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.energy = power
    obj.data.shape = "DISK"
    obj.data.size = size
    obj.data.color = color
    orient(obj, (0, 0, 1))


def import_house(project, stl, units):
    bpy.ops.wm.stl_import(filepath=str(stl), global_scale=units)
    obj = bpy.context.selected_objects[0]
    obj.name = project.name
    obj.data.name = "Ornament"
    # Keep framing consistent across uniform changes to the ornament width.
    if project.studio.get("views"):
        ratio = obj.dimensions.x / (project.studio["reference_width"] * units)
        x, y = project.studio["origin"]
        obj.location = Vector((-x, -y, 0)) * (units * ratio)
    else:
        ratio = 1
        # STL import stores the units on the object transform, while
        # bound_box is in mesh-local coordinates.
        midpoint = (Vector(obj.bound_box[0]) + Vector(obj.bound_box[6])) / 2
        center = obj.matrix_world @ midpoint
        obj.location -= Vector((center.x, center.y, 0))
        bpy.context.view_layer.update()
        if (obj.matrix_world @ midpoint).xy.length > .0001:
            raise ValueError("Could not center the imported mesh")
    return obj, ratio


def quicklook(project, stl):
    """Store just the house in USDZ and reimport it to verify size and face count."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj, _ = import_house(project, stl, .001)
    obj.data.materials.append(material("Ivory", (.92, .822, .682), .57))
    dimensions, faces = obj.dimensions.copy(), len(obj.data.polygons)
    path = str(project.preview / (project.name + ".usdz"))
    bpy.ops.wm.usd_export(filepath=path, selected_objects_only=True,
                          export_materials=True, generate_preview_surface=True,
                          convert_orientation=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.usd_import(filepath=path)
    [mesh] = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if (mesh.dimensions - dimensions).length > 1e-6 or len(mesh.data.polygons) != faces:
        raise ValueError("USDZ dimensions or polygon count changed")
    print(f"USDZ verified, {faces} triangles, dimensions in metres {list(dimensions)}")


def studio(project, stl, draft):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = .01
    scene.unit_settings.length_unit = "MILLIMETERS"
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12 if draft else 24
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 3
    scene.render.resolution_percentage = 60 if draft else 100
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.image_settings.file_format = "PNG"
    scene.world = bpy.data.worlds.new("Softbox")
    background = scene.world.node_tree.nodes["Background"]
    background.inputs[0].default_value = (.84, .88, 1.0, 1.)
    background.inputs[1].default_value = .22

    obj, ratio = import_house(project, stl, .1)
    obj.data.materials.append(material("Porcelain PLA", (.91, .823, .667), .58, .0065))
    bpy.ops.mesh.primitive_plane_add(size=1000, location=(0, 0, -.003))
    plane = bpy.context.active_object
    plane.name = "Backdrop"
    plane.data.materials.append(material("Evergreen linen", (.022, .068, .064), .97))
    light("Window", (-7, -7, 11), 4.25, 1420, (1, .945, .85))
    light("Soft fill", (9, -6, 6), 7, 403, (.80, .89, 1))
    light("Edge", (4, 6, 8), 5, 1260, (1, .95, .80))

    out = project.build / "draft" if draft else project.preview
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.camera_add()
    camera = scene.camera = bpy.context.active_object
    camera.data.type = "ORTHO"
    # Save a ready-to-render scene using the main camera framing.
    views = project.studio.get("views") or auto_views(obj, project.name)
    for name, (azimuth, elevation, size, target, w, h) in views.items():
        if draft and name not in list(views)[:3]:
            continue
        a, b = radians(azimuth), radians(elevation)
        aim = Vector(target) * ratio
        camera.location = aim + Vector((sin(a)*cos(b), -cos(a)*cos(b), sin(b))) * 36
        orient(camera, aim)
        camera.data.ortho_scale = size * ratio
        scene.render.resolution_x, scene.render.resolution_y = w, h
        if name == project.name and not draft:
            scene.render.filepath = "//" + project.name + ".png"
            bpy.context.preferences.filepaths.save_version = 0
            bpy.ops.wm.save_as_mainfile(filepath=str(out / (project.name + ".blend")), compress=True)
        scene.render.filepath = str(out / (name + ".png"))
        bpy.ops.render.render(write_still=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("house", type=house_argument, help="House directory containing ornament.json")
    parser.add_argument("--draft", action="store_true", help="Render three quick views to .build/draft")
    parser.add_argument("--staged", action="store_true", help="Read the latest mesh in .build")
    args = parser.parse_args()
    project = args.house
    print(f"Rendering {project.name} with Blender {bpy.app.version_string}", flush=True)
    stl = (project.build if args.staged else project.prints) / (project.name + ".stl")
    if not stl.is_file():
        parser.error(f"Missing {stl}. Build the house mesh first.")
    if not args.draft:
        project.preview.mkdir(exist_ok=True)
        quicklook(project, stl)
    studio(project, stl, args.draft)


if __name__ == "__main__":
    main()
