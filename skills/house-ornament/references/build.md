# Building and checking a house

Run `uv run --locked scripts/build.py houses/<slug> <task>` from the workshop root. The selected folder contains `ornament.json`. Its `name` matches the OpenSCAD file stem. All output paths below are relative to that folder. The draft command stages a mesh and three previews in `.build/`. It leaves finished output alone. `meshes` checks and exports STL. `projects` adds the Bambu projects and local trial slices. `render` uses the current exported STL. `all` rebuilds everything. Recheck `Print/` and `Preview/` for stale manually saved images before sharing. Preserve user edits.

## Additional print sizes

Use the same SCAD file, settings and references for every width. The primary build uses the source's `width_mm`. For another size, add the same flag to all tasks, including a separate `render` if used.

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
    "64.8": {"wall_loops": 4, "infill_percent": 15, "infill_pattern": "lightning"}
  }
}
```

Each field is optional. The defaults are two wall loops, 7% infill and Gyroid. Use a positive integer for `wall_loops`, a number from 0 to 100 for `infill_percent` and a Bambu sparse pattern identifier for `infill_pattern`. The builder translates `rectilinear` to `zig-zag`. It selects the entry matching `--width-mm` or, without the flag, the measured width of the main STL. A cropped sample uses the same settings as the full model. The optional balance modifier still controls its own region.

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
