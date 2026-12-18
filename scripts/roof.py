"""Orient aligned infill across the contours of each broad sloping roof."""
import manifold3d as md
import numpy as np
import trimesh

# Roughly one rib pitch square at 6%. Ignore hardware, trim and thin slivers.
MIN_AREA_MM2 = 36


def roof_regions(mesh):
    """Return XY footprints by downslope axis, largest first. Opposite pitches share ribs."""
    normals = mesh.face_normals
    # The projected outward normal points down the slope. Exclude flat tops,
    # vertical trim, nearly vertical siding and downward-facing soffits.
    slopes = np.flatnonzero((normals[:, 2] > .34) & (normals[:, 2] < .99985))
    angles = np.rint(np.degrees(np.arctan2(normals[slopes, 1], normals[slopes, 0]))) % 180
    regions = {}
    for angle in np.unique(angles):
        triangles = mesh.triangles[slopes[angles == angle], :, :2]
        # Merge adjacent triangles before filtering so STL tessellation doesn't
        # turn a large roof into a collection of tiny pieces of trim.
        plan = md.CrossSection(list(triangles))
        parts = [part for part in plan.decompose() if part.area() >= MIN_AREA_MM2 and
                 not part.offset(-1).is_empty()]
        if parts:
            regions[int(angle)] = md.CrossSection.batch_boolean(parts, md.OpType.Add).simplify(.01)

    # Use a single direction per vertical column. Resolve any stacked surfaces
    # in favor of the broader roof. Only secondary axes need modifier geometry.
    assigned = md.CrossSection()
    result = {}
    for angle in sorted(regions, key=lambda a: -regions[a].area()):
        plan = regions[angle] - assigned
        if plan.area() >= MIN_AREA_MM2:
            result[angle] = plan
            assigned = assigned + plan
            print(f"Roof ribs {angle}° over {plan.area():.1f} mm², XY bounds {plan.bounds()}")
    return result


def crop_regions(regions, mesh):
    """A porch sample retains its position in the full model's coordinate system."""
    crop = md.CrossSection.square(mesh.extents[:2]).translate(mesh.bounds[0, :2])
    clipped = {angle: plan ^ crop for angle, plan in regions.items()}
    return {angle: plan for angle, plan in clipped.items() if not plan.is_empty()}


def roof_volume(plan, height, base_height):
    """Carry each rib from the floor or an explicit base all the way to the roof."""
    solid = plan.extrude(height - base_height).to_mesh()
    block = trimesh.Trimesh(solid.vert_properties[:, :3], solid.tri_verts, process=False)
    if not block.is_volume:
        raise ValueError("Invalid roof modifier. Check the projected roof outlines.")
    center = block.bounds.mean(axis=0)
    block.apply_translation(-center)
    return block, center + [0, 0, base_height]


def _inside(plan, x, y):
    """Even-odd point test for disjoint regions and holes in the footprint."""
    inside = np.zeros(len(x), dtype=bool)
    for polygon in plan.to_polygons():
        x0, y0 = polygon[-1]
        for x1, y1 in polygon:
            if y0 != y1:
                inside ^= ((y0 > y) != (y1 > y)) & (x < x0 + (y - y0)*(x1 - x0)/(y1 - y0))
            x0, y0 = x1, y1
    return inside


def check_ribs(gcode, origin, regions, base_height):
    """Measure long sparse strokes separately in each footprint in model coordinates."""
    strokes = []
    x = y = z = 0.
    sparse = False
    with gcode.open() as lines:
        for line in lines:
            if line.startswith("; Z_HEIGHT:"):
                z = float(line.split(":")[1])
                sparse = False
            elif line.startswith("; FEATURE:"):
                sparse = line.strip() == "; FEATURE: Sparse infill"
            elif z > base_height and line.startswith(("G0 ", "G1 ")):
                fields = {s[0]: float(s[1:]) for s in line.partition(";")[0].split()[1:]
                          if s[0] in "XYE"}
                xx, yy = fields.get("X", x), fields.get("Y", y)
                # Skip the short return strokes between adjacent ribs.
                if sparse and fields.get("E", 0) > 0 and (xx-x)**2 + (yy-y)**2 > 7**2:
                    strokes.append(((x+xx)/2, (y+yy)/2, xx-x, yy-y))
                x, y = xx, yy

    x, y, dx, dy = np.asarray(strokes).reshape(-1, 4).T
    directions = np.degrees(np.arctan2(dy, dx))
    for angle, plan in regions.items():
        selection = _inside(plan, x-origin[0], y-origin[1])
        delta = abs((directions[selection] - angle + 90) % 180 - 90)
        matches = np.count_nonzero(delta < 1)
        print(f"Roof {angle}°: {matches}/{len(delta)} long sparse strokes aligned")
        if not len(delta):
            print("Inspect narrow or solid roof region in Preview. No long sparse strokes measured.")
        elif matches * 2 < len(delta):
            print("Warning: check roof direction and overlapping modifiers in Preview.")
