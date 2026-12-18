---
name: house-ornament
description: Build, revise or resize a printable 3D house miniature or Christmas ornament from an address, photographs, map views or owner corrections. Use for requests like "make a model of the house at [address]", alternate print sizes from one OpenSCAD model, Blender, STL, Bambu Studio 3MF and hanging-balance work.
---

# House ornament

Guide the user from an address to a recognizable, printable miniature. Do the modeling and verification yourself. Use the project README as the running record across sessions.

## Start with the address

1. Identify the target and any already supplied images or links. Check the current project and `houses/*/README.md` for a match before creating anything. For a revision, resume that folder and preserve earlier corrections. Store local projects under `houses/<slug>/`. Git ignores `houses/`, so keep real addresses, project links and models there. Use fictional examples in shared documentation.
2. If the locality or building is ambiguous, resolve it from the supplied context or ask for the missing city, state, pin or unit. Avoid making the user answer a questionnaire. Assume today's appearance, **both 1:220 and 1:160 for new houses**, a one-piece hanging ornament, single-color PLA and a Bambu P2S with a 0.4 mm nozzle unless the request says otherwise. For an ambiguous display model, ask about the hanger. Mention assumptions while working.
3. For a new house, run [scripts/start.py](scripts/start.py) with Python 3 from the user's chosen workspace. Pass the full address as one quoted argument. It creates `houses/<slug>/` in the workspace. From inside an existing house it creates a sibling. Optional `--parent` selects another container and `--slug` sets a short folder name. Use the script located beside this skill, including when called via a symlink. It creates a model, settings and notes, then prints the workshop location and exact draft command. It refuses collisions. Keep all build tools, the lockfile and the Python environment at the workshop root. Keep photos in `References/`, finished prints in `Print/`, previews in `Preview/` and intermediate files in `.build/` within that house. Preserve originals supplied outside the project.
4. Tell the user where the photo folder is. Offer an easy next step such as “I’ll look for current street and roof views. If you have a front or backyard photo, drop it in References. Tell me if you want a different era or a detail you especially remember.” Use the actual folder path. Continue work that does not depend on a reply.

## Check both maps and public listings

Inspect supplied photos, screenshots and owner corrections first. When researching an address, use **both** services even if the first gives a clear view. Respect browsing limits, use a requested tab when specified and keep private photos local. On revisions, reuse documented views and revisit missing, stale or disputed evidence as needed.

1. In **Google Maps**, inspect Street View from the front and along the street from either side. Check older dates when foliage or renovations obscure details. Save a top-down satellite view to trace the roof and driveway, then try [Globe view](#google-maps-globe-view-on-desktop).
2. In **Apple Maps**, save and reopen any view the user has positioned before moving the camera or dismissing a pin. Inspect Look Around and satellite imagery. Rotate and tilt toward the rear and both back corners to check roof intersections, setbacks and hidden sides. If the web view lacks those controls, use [Apple Maps 3D on Mac](#apple-maps-3d-on-mac).
3. For **every new address**, search the full address and locality for public real estate listings, even when owner photos and map views are clear. Check active and past listings on sites such as Redfin, Zillow, Realtor.com or a local brokerage. Open the property page and inspect the gallery for exterior views, especially entrances, window groups, side walls, rear additions and aerial photos.
4. Match the address and building across views using camera direction, visible numbers, the driveway, neighboring buildings and roof outline. A panorama label can refer to the camera's side of the street. Check for renovations since the listing. Resolve conflicts against the requested era, dated photos and owner corrections. Flag what remains uncertain.
5. Save the views as you go using the steps below. Fill gaps with supplied photos, local aerial imagery or municipal footprints. If a key detail remains unresolved, ask for a specific photo or screenshot with a framing hint. With no usable view, prepare the project and explain what is missing. Never present the starter as the real building.

### Google Maps Globe view on desktop

- Save any view the user has positioned before moving the camera, or open its map URL in a separate tab. Center the house and zoom in. Open **Layers → More** to show **Map details**, select **Satellite** under **Map type**, then check **Globe view** if it is off. Close the panel. If the limited map lacks these controls, try a full desktop browser such as Chrome. Record any remaining coverage gap.
- On a Mac, hold **Cmd** and drag on the map horizontally to rotate and vertically to tilt. You can also use the **3D** button to tilt. When it reads **2D**, the view is already tilted. For keyboard control, focus the map itself, then use **Shift + Left/Right** to rotate and **Shift + Up/Down** to change tilt. Check the compass and visible walls after each move. Pan to recenter the same roof as needed.
- Capture the back as squarely as possible, then try both rear corners and any hidden sides. Wait for roof and wall textures to resolve. If a clipped screenshot shows gray gaps, capture the full viewport and keep the map region with its credits. Record useful viewing directions, headings and tilts with the source links. Compare multiple angles against street photos and Apple Maps before inferring details from warped surfaces.

### Apple Maps 3D on Mac

- Center the roof in Satellite view and switch to 3D. To rotate, **press and hold the center of the compass**, drag left or right, then release. If the heading stays fixed, try dragging up or down from the same point. As a keyboard fallback, focus the map and use [Option–Left Arrow or Option–Right Arrow](https://support.apple.com/guide/maps/mps36380d1ed/mac).
- Check that the heading changed and the expected walls came into view. Recenter the same roof as needed. Use the View Angle slider to adjust the tilt. Save the rear and both back corners with their compass headings and View Angle readings.
- If the screenshot shows only gray or blank imagery behind the controls, preserve the camera position and the last verified image. Let the textures load and retry once. If the capture is still blank, try a screen-region capture before moving the camera.
- Bring Maps to the front, or ask the user to do so if needed. Verify that the intended map area is unobstructed. With Screen Recording access, run `screencapture -x -R<x>,<y>,<width>,<height> "<house>/References/Apple-3D-Rear-Region.png"`. Substitute the current rectangle in screen points and a unique path for this view. Exclude the sidebar and unrelated windows. Reopen the PNG and check the building and framing. If you cannot verify the region or lack access, skip the command.
- If the view is still missing, tell the user they can also take the screenshot themselves. Name the missing angle and link the actual photo folder. For example, “If you can see the rear wall in Maps, press **Shift–Command–4** and drag around the house and compass. Drop the screenshot into `References/` and I’ll use it.” Continue with other evidence while they decide.

### Save map and listing screenshots locally

- For each map service, save a clear front view and an overhead view of the roof and lot when available. Save any additional oblique, historical or 3D views used for modeling or resolving a discrepancy. Wait for imagery to load. If a pin covers the house, keep a labeled view for identification and capture a second view with the pin dismissed.
- For listings, save useful exterior views once, even if several sites share the same gallery. Link to the property page and record the listing or sale date separately from the photo date, which may be unknown. If no usable public listing is available, note that in the house README and continue with other evidence.
- Use the browser or Maps app screenshot controls. Preserve visible attribution and imagery dates, and avoid unrelated personal information. Write the actual image files to the house's git-ignored `References/` folder. Use descriptive names such as `Google-StreetView-Front-2019-07.jpg` or `Apple-Satellite-Roof.png`, matching the file format. Preserve earlier images and user originals. On revisions, reuse verified files and give new captures distinct names.
- Reopen each saved file and confirm the intended building and framing. In the house README, link each file with a relative path alongside its source URL, viewing direction, date checked, imagery date if shown and what it establishes. Distinguish screenshot dates from imagery dates. A search link alone doesn't count as a check.
- Respect access and capture limits. If a view is unavailable or can only be inspected, record which view and why, keep any useful source link and observations, and continue with the remaining references. Report any missing captures to the user.

## Measure the house for both scales

Aim to reproduce **horizontal architectural dimensions within 5%** where the evidence allows. Honor a requested scale, finished width or percentage. Preserve existing sizes on revisions. For a new house, calculate both finished widths from the same unrounded measurements, rounding each to 0.1 mm. Keep the starter’s `companion_width_mm` echo so the default build produces both scales. For an explicit single size, set `build_both = false` and use the requested scale or width. For an existing house, add missing sizes with `--width-mm`.

1. Choose a long, clearly identifiable span such as the full roof from eave to eave. Prefer an owner measurement or dimensioned plan for the requested era. Look for calibrated county or municipal aerials in addition to both maps. On a top-down image, multiply the span in pixels by the ground distance per pixel, or use the ratio to a visible scale bar in the same image. Measure along the building axes. Use tilted views for shape and heights.
2. Cross-check matching endpoints with independent evidence where available. Distinguish walls from eaves, especially for reported garage dimensions or building footprints. Parcel boundaries can calibrate an image when they are identifiable. Lot width alone cannot establish roof width. Check depth as well as width to catch distorted proportions.
3. If estimates differ by more than 5% of the best-supported span, recheck endpoints, units, perspective, tree cover and renovations. Record the range and explain which source you used. If evidence is weak, flag the scale as approximate and ask for one specific exterior measurement if helpful. Continue with a provisional draft when possible. With no defensible real-world span, label the draft unscaled and leave scale verification open.
4. [Calculate the finished width](references/build.md#calculate-the-finished-width) for each scale before the first house draft. Record the endpoints, sources, dates, calibration, cross-check, uncertainty, scale and width in the house README. Give the user the estimated scale and finished dimensions at review. Report uncertain heights and roof pitches separately. Keep print-driven adjustments to trim, fragile projections and hanging hardware identifiable.

## Reconstruct this house

- Work in street-facing coordinates. X increases to the viewer's right, Y toward the backyard, Z up from the build plate. Account for reversal in rear views. Measure wing widths, setbacks, roof ridges, valleys, chimney position, and porch depth from the plan. Use front and oblique images for story heights, window groups, trim, siding, stairs and recognizable landscaping. Use shared ratios to reconcile perspective. Distinguish observations from inferred or hidden faces.
- Replace the example geometry in `House.scad` with the actual design. Build the main volumes first, then the silhouette and signature details. Favor readable relief and continuous, overlapping solids. Bevel unsupported eaves and keep the base flat. Adapt gables, railings, house numbers and landscaping to this house. A chimney can hold the cord if its location and material around the opening permit it. Otherwise start with a ridge tab near the expected balance point. Preserve the source's suspension echo for hanging models.

## One canonical model, multiple print sizes

Keep the architecture and owner corrections in one editable OpenSCAD source per house. Read the current width and the house README first. For a percentage request, multiply the width of the print the user means by the percentage. For example, 60% of 108 mm is 64.8 mm. State the target width and resolve any ambiguity about the starting size.

- **Architecture** — Keep the reference dimensions stable. Scale the footprint, walls, roof and opening positions together by `width_mm / reference_width`. Leave camera and modifier reference widths in their original coordinate system.
- **Fine detail** — Set minimum finished thicknesses and clear gaps for the chosen nozzle and material. Inside the scaled geometry use `max(nominal, minimum_mm / factor)`. Simplify crowded grids, slats or bars while preserving the distinctive layout. Keep free-standing pieces strong and support projecting ledges. Verify the actual toolpaths.
- **Functional features** — Size the cord passage, surrounding material and clearances in finished millimetres. Scale the mounting position with the roof and seat the tab securely. Echo the finished suspension point and opening. For a chimney, keep the hole clear and check the remaining wall thickness. Audit older sources for uniform scaling before offering a smaller size.

Use the [size workflow](references/build.md#additional-print-sizes) for each alternate width. Keep size-specific adjustments in the same design, preserve existing outputs and record the sizes, files, simplifications, checks and estimates in the house README. Rebuild affected sizes after revisions or mark stale outputs clearly. A successful build at one size only verifies that size.

## Review and finish

Run from the shared workshop root. Resolve the skill symlink and go up two directories from the skill folder to find the workshop. Use the selected house directory as the first argument, replacing `houses/lake-house` below. For a house outside this workshop, use its absolute path. The scripts use one pinned uv environment and installed desktop tools. Read [the build notes](references/build.md) for balance tuning, samples, camera settings and troubleshooting.

```sh
uv run --locked scripts/build.py houses/lake-house draft
uv run --locked scripts/build.py houses/lake-house projects --compare
uv run --locked scripts/build.py houses/lake-house all --compare
```

- Run the commands above once per new house. They build 1:220 in the primary folders and 1:160 in separate width folders. Check both drafts, both slices and both sets of outputs. An explicit `--width-mm` selects only that width. A standalone `render` uses one existing STL per call. See the [size workflow](references/build.md#additional-print-sizes).
- Start with two walls and **6% Aligned Rectilinear** on the solid floor without a Gyroid base. Map the ridges and slope axes for the main roof, wings, hips, dormers and porch. Check the builder’s [automatic rib directions](references/build.md#roof-direction) against that map. Opposite slopes share an axis. Crossed wings need separate directions. Keep ribs running up the slope so they cross long roof passes.
- For each width, check **Global → Strength**, **Objects** and the actual sliced paths at several heights in every roof region, including junctions. Compare the innermost roof pass to the preceding layer. Measure long gaps between contacts and check that ribs continue down to the floor. Investigate missing regions or direction warnings before delivery. Record directions, worst sampled gaps, weight, balance and outstanding physical tests in the house README. Smaller layers alone can leave spans unsupported.
- Preserve requested [wall and infill settings](references/build.md#wall-loops-and-infill-by-width) under `print_by_width_mm`. Explicit Lightning keeps its 3 mm base with 20% Gyroid unless overridden. Verify any base transition. Recheck floor flex, roof finish and hang before a batch. Open the exact 3MF as a project at 100% in its saved orientation.
- Inspect the actual images in the selected house's `.build/draft/` or `.build/<width>mm/draft/`. Show a clear front or three-quarter preview early, mention specific uncertainties and invite useful corrections, especially roof placement, opening counts and unseen sides. Use the available question tool when a decision matters. Continue independent checks while waiting. Pause for review only when requested or evidence is inadequate. Record corrections and regenerate affected outputs.
- Check each size independently for finished dimensions, a single printable solid, cord clearance, visible details, slice warnings and hanging balance. Tune the eye or modifier from that size's slice. The default project has no balance modifier. Inspect the rendered views and tell the user to leave finished projects at **100%** in the slicer. If an application is unavailable, complete the possible outputs and identify what remains unverified.
- Update the house README with the final decisions, reference list, links, print settings, estimates and known limitations. Add a relative link to the house in the local `houses/README.md`. Deliver the rendered preview, editable source, STL, P2S 3MF, Quick Look USDZ and Blender scene when available. Explain how to thread the hanger and open the 3MF as a project. Keep original photos local. Do not upload assets, send messages or initiate a print unless requested.

### OpenSCAD startup check

On macOS, run this in the normal sandbox from the workshop root before `draft`, `meshes`, `projects` or `all`. Use the same house path and `OPENSCAD` override as the planned build. The `render` task uses an existing STL and can skip the check.

```sh
python3 scripts/openscad.py houses/lake-house
```

The check inspects the selected app bundle without launching OpenSCAD. On Apple Silicon, it reports the known startup failure when the app bundles Qt 6.8 with the affected CPU check and the sandbox denies the read-only `hw.optional.neon` probe. Even a version command can crash in that setup. [OpenSCAD issue](https://github.com/openscad/openscad/issues/6712)

- If the check reports this failure, request one-time approval to run the exact build command outside the sandbox. Preserve its task, width and other flags. If approval is unavailable or denied, report the blocker and continue work that can use existing files. Avoid retrying OpenSCAD in the same sandbox.
- A silent exit with status zero lets the build proceed normally. The builder runs the same check before creating output.

## Learn from problems

At review, delivery or a blocker, check whether a misleading reference, repeated correction, failed build or workaround exposed a gap in the shared workflow. If so, tell the user what went wrong, what helped and the smallest change that would prevent a repeat. Name the file and propose specific wording or a test. Continue the ornament work while the suggestion is pending. Skip this step when there is no useful lesson.

Keep individual design choices in the house README. For example, if a rear view led to swapped windows, suggest checking left and right against a fixed landmark before modeling the rear. Once approved, put workshop-wide rules in `AGENTS.md` and detailed steps in this skill. Update any affected templates, scripts or tests, check both guides for consistency and follow the workshop's verification instructions.
