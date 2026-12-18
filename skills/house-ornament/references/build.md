# Building and checking a house

Run `uv run --locked scripts/build.py houses/<slug> <task>` from the workshop root. The selected folder contains `ornament.json`. Its `name` matches the OpenSCAD file stem. All output paths below are relative to that folder. The draft command stages a mesh and three previews in `.build/`. It leaves finished output alone. `meshes` checks and exports STL. `projects` adds the Bambu projects and local trial slices. `render` uses the current exported STL. `all` rebuilds everything. Recheck `Print/` and `Preview/` for stale manually saved images before sharing. Preserve user edits.

## Calculate the finished width

For new houses, [measure a real span](../SKILL.md#measure-the-house-for-both-scales) and locate the same endpoints in the reference geometry. Build both 1:220 and 1:160 by default. Compute each width directly from the measured span before rounding. Scaling an already rounded width can shift the result by 0.1 mm. Convert metres to millimetres by multiplying by 1000, or feet by 304.8.

`finished width in mm = (real span in mm / scale denominator) × (reference_width / reference_span)`

- For the full architectural width, the last ratio is 1. A 40 ft roof prints at 55.4 mm at 1:220 and 76.2 mm at 1:160. For a partial span, use matching reference units. A measured 8.8 m wall spanning 88 units in a 108-unit design gives a 40 mm wall and 49.1 mm overall at 1:220, or a 55 mm wall and 67.5 mm overall at 1:160.
- In a new [House.scad](../assets/House.scad), replace the fictional `real_span_m` and set `reference_span` and `scale_denominator`. The starter rounds only the final `width_mm` to 0.1 mm. Use that width for any `print_by_width_mm` entry. For one requested size, set `build_both = false` and change `scale_denominator` or set `width_mm` directly. Keep the reference geometry, camera and modifier coordinate systems stable.
- Verify the exported width and compare a second architectural span against its real measurement divided by the scale denominator. Exclude the eye and deliberately oversized details from the scale check. Record any discrepancy. If the model cannot fit the printer at the target scale, explain the limit and propose a suitable size before changing scale.

## Additional print sizes

Use the same SCAD file, settings and references for every width. The primary build uses the source's `width_mm`. On new projects the starter also echoes `companion_width_mm` for 1:160. With no width flag, `draft`, `meshes`, `projects` and `all` repeat the same task and comparison settings for that second width. For example, an 11 m roof gives a primary width of 50 mm and a second build under `68.8mm/`. Keep the echo when replacing the starter geometry. For existing sources without that echo the original single build remains unchanged. An explicit width or a standalone `render` always processes one size. For another size, add the same flag to all tasks, including a separate `render` if used.

```sh
uv run --locked scripts/build.py houses/lake-house draft --width-mm 64.8
uv run --locked scripts/build.py houses/lake-house projects --compare --width-mm 64.8
uv run --locked scripts/build.py houses/lake-house all --compare --width-mm 64.8
```

The builder passes `width_mm` to OpenSCAD for the house and optional sample. It checks the full model's X extent against the request within 0.01 mm. Any explicit width selects separate folders such as `.build/64.8mm/`, `Print/64.8mm/` and `Preview/64.8mm/`. Use those folders in place of the primary paths below. A repeat build at the same width refreshes that size. Preserve user edits before rebuilding.

The width flag selects geometry already defined in the source. Check older models for a scaled bore, thin posts or hardware and add physical minimums where needed. Keep architecture in reference units. See the [starter sash and eye](../assets/House.scad) for one way to separate fine relief from fixed-size hardware. For each size inspect the actual G-code for missing bars, closed gaps and unsupported sections. Recheck the hanger, sample and balance independently. A modifier's reference width scales its box, but its density and fit still need verification. Document any size-dependent tuning so a rebuild reproduces it. Open the matching 3MF as a project at 100%.

### Wall loops and infill by width

Add `print_by_width_mm` to the house's `ornament.json`. Use the finished width in millimetres as a numeric string. For example, this configuration changes only the 64.8 mm build of a fictional cottage.

```json
{
  "name": "House",
  "modifier": null,
  "print_by_width_mm": {
    "64.8": {
      "wall_loops": 3, "infill_percent": 8, "infill_pattern": "alignedrectilinear"
    }
  }
}
```

Each field is optional. Sizes without overrides use two wall loops and **6% Aligned Rectilinear**. Use a positive integer for `wall_loops`, a number from 0 to 100 for `infill_percent` and a Bambu identifier for `infill_pattern`. Ordinary `rectilinear` maps to `zig-zag` and alternates direction. Explicit alternative patterns retain the previous 7% fallback when density is omitted. The builder uses `--width-mm` or the measured width of the main STL. Keep crops in the full model's coordinates so the same settings and roof regions apply.

With the aligned pattern the 0.4 mm nozzle profile uses 0.38 mm sparse lines, 1.5 mm for both anchor settings, a 0.50 mm internal solid line width and 50 mm/s for floating vertical shells. At 0.12 mm layers this gives roughly 5.9 mm rib spacing. Treat that spacing as a starting point. The five solid bottom layers total 0.68 mm. Ribs rise directly from that floor without a Gyroid base. Check stiffness and sound on the first print. Only add reinforcement if needed and recheck the weight.

### Roof direction

1. Map each major roof plane using the street-facing SCAD axes. Run the ribs along the direction of steepest slope, perpendicular to the long contour passes. A ridge parallel to X needs 90° ribs along Y. A ridge parallel to Y needs 0° ribs along X. A 30° ridge needs 120° ribs. The two sides of a gable share one axis. Hips and crossed gables can need several.
2. Leave `infill_direction` absent for automatic alignment. The builder projects upward-facing sloped triangles into plan view, rounds the downslope axis to whole degrees modulo 180 and groups equal axes. The largest projected group supplies the global direction. Other groups get **Roof ribs** modifiers covering their footprint from the floor or optional base through the roof. These set only direction. The builder repeats the analysis at each width. With no broad slope it falls back to 90°.
3. Check the reported XY bounds against the plan. The filter skips near-flat or nearly vertical surfaces, pieces under 36 mm² and strips too narrow to contain a 1 mm radius circle. Overlapping projections favor the larger group. Inspect small dormers, curved roofs, stacked roofs, hanger cutouts and valleys separately. A numeric `infill_direction` from 0 up to but excluding 180 in a width entry forces one global angle and disables automatic regions for that width. For local corrections, edit or add a direction modifier over the affected footprint in Studio, save a separate project and verify the new slice. Record manual edits before rebuilding.
4. Open the 3MF as a project at 100% in the saved orientation. Inspect **Global → Strength**, **Objects** and Preview by line type. The builder compares modifier settings after re-export and reports how many sparse strokes over 7 mm have the intended angle, using their midpoints. This diagnostic cannot establish coverage on its own. Check eaves, mid-slope, ridges and junctions in each region. Compare the innermost long roof line to infill immediately below it. Measure the longest stretches without contact and trace those ribs down through earlier layers. Check that balance modifiers preserve the intended support. If spans are long, correct the direction or increase local density and re-slice. Record sampled gaps, mass and predicted tilt by size. Test the physical print before making multiples.

**Reinforcing a flat floor**

- Selecting Lightning automatically adds a **Gyroid base** modifier on the next build, including for existing Lightning configurations. The height defaults to 3 mm from the plate at every scale. The five solid bottom layers occupy the first 0.68 mm on the stock profile. The remaining base depth gets 20% Gyroid. Lightning resumes above the box without a solid separator.
- Adjust `base_infill_height_mm` in finished millimetres and `base_infill_percent` as a number strictly between 0 and 100. Use a height above the solid floor and below the top of the part. For plain Lightning, set the height to 0 and omit the percentage. Other patterns get a base only with an explicit positive height.
- Open the 3MF **as a project** and inspect **Objects → Gyroid base**. The STL contains geometry only. The builder uses the exported component translation so the box starts at the underside even for an off-center model. It checks the modifier after Studio re-export and reports sparse filament on either side of the boundary. A missing base or a failure to drop at the switch to Lightning needs inspection. Verify coverage and branch support in Preview, typically at 2.96 and 3.08 mm. The filament comparison is a diagnostic, not a strength test.
- Use `--compare` to compare with the same global settings without roof, base or balance modifiers. Keep a balance box above any reinforced base. Record both weight and hanging balance for the final slice. Test floor flex, sound and hanging on a real print.

Run `projects --compare` or `all --compare` for each affected size and check the new balance. The builder marks the process overrides in `different_settings_to_system` and checks the wall count, density and pattern in both the 3MF and the G-code. Missing override markers can let desktop Studio restore the system preset even when the command-line slice looks right. To check the desktop result, open the matching 3MF as a project at 100% and inspect **Global → Strength → Walls** and **Sparse infill**.

## Geometry and slicing

- OpenSCAD needs the Manifold backend. The Python renderer uses Blender via the shared, locked `bpy` dependency. The builder finds OpenSCAD on PATH and uses the installed macOS Bambu Studio and BBL profiles. Override locations with `OPENSCAD`, `BAMBU_STUDIO` and `BAMBU_PROFILES` if necessary. The included slicing profile targets a P2S, PLA Basic and a textured PEI plate. If the hardware changes, adapt presets, filenames and checks before calling a project compatible.
- Check for a single positive watertight solid, clean triangles and no floating layers. Review bridges in the viewport and the reported layer heights. Look for fine details that the nozzle may omit. For a risky entry or railing, edit the `porch_test` crop in the SCAD source to include a connected section down to the bed, then add a distinct `"sample": "Entry-test"` to `ornament.json`. This produces a small full-scale test alongside the complete model.
- Default views fit the printed bounding box. Customize one house in its own `ornament.json`. For detail shots, use an optional `studio` object with `origin` (XY in mm), `reference_width` (mm) and `views` mapping names to `[azimuth, elevation, frame_width, [x,y,z], pixel_width, pixel_height]`. Angles are degrees. Frame width and target use 10 mm units relative to the origin. Include the model stem as the first view for the saved scene. Check framing and compare front, rear and both ends to the evidence.

## Hanging balance

1. Keep the cord passage front to back for the included teardrop check. Echo the opening's apex XYZ and nominal diameter in final mm as in the template. Inspect material above the opening and the approach on both sides. The virtual pin tests clearance. Check strength on a physical print. For a different bore axis or shape, adjust the check. Disable the eye and its echo for a display model.
2. Slice first with `"modifier": null`. Compare the estimated XY center of the deposited paths with the suspension XY. The calculation assumes a single material, an upright stationary part and relative linear extrusion. Avoid using it unmodified for detachable supports, a brim or multiple parts. Move a flexible ridge tab toward the measured center and re-slice. Keep an accurately located chimney fixed.
3. If the hanger must stay fixed, add mass beyond the hanger on the side opposite the measured center. Place a rectangular infill region entirely inside that part of the building. Edit the project's `modifier` object with `low` and `high` XYZ corners in mm, a numeric `density` percentage and `pattern` such as `cubic`. Optional `reference_width` scales the box proportionally with overall model width. A useful first estimate of added grams is current grams times horizontal offset divided by the distance from the hanger to the proposed region's center along that same line.
4. Run `projects --compare` to slice both arrangements. Tune the placement, volume or density until the predicted offset is small relative to the suspension height above the center of mass. An offset under 0.5 mm is a useful starting goal at 108 mm width. Avoid an unnecessarily heavy ornament. Report the remaining uncertainty. If the needed mass is impractical, prefer a better-placed separate tab.
5. The script re-exports modified projects through Studio and compares the saved density and pattern. A successful slice alone can hide a substitution. Bambu stores the Rectilinear sparse pattern as `zig-zag`. It can silently substitute Cubic for the literal `rectilinear`. Inspect `.build/<name>/sliced/result.json` and the log before claiming success. The stock P2S end sequence has produced a separate `T65535` diagnostic even for a cube. Report any relevant diagnostics without changing the vendor end code. Recommend testing one real print.
