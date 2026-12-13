---
name: house-ornament
description: Build or revise a printable 3D house miniature or Christmas ornament from an address, photographs, map views or owner corrections. Use for requests like "make a model of the house at [address]" and for its OpenSCAD, Blender, STL, Bambu Studio 3MF and hanging-balance work.
---

# House ornament

Guide the user from an address to a recognizable, printable miniature. Do the modeling and verification yourself. Use the project README as the running record across sessions.

## Start with the address

1. Identify the target and any already supplied images or links. Check the current project and `houses/*/README.md` for a match before creating anything. For a revision, resume that folder and preserve earlier corrections. All houses live under `houses/<slug>/`. Keep the workshop root free of individual models, references and build outputs.
2. If the locality or building is ambiguous, resolve it from the supplied context or ask for the missing city, state, pin or unit. Avoid making the user answer a questionnaire. Assume today's appearance, 108 mm wide, one-piece hanging ornament, single-color PLA and a Bambu P2S with a 0.4 mm nozzle unless the request says otherwise. For an ambiguous display model, ask about the hanger. Mention assumptions while working.
3. For a new house, run [scripts/start.py](scripts/start.py) with Python 3 from the user's chosen workspace. Pass the full address as one quoted argument. It creates `houses/<slug>/` in the workspace. From inside an existing house it creates a sibling. Optional `--parent` selects another container and `--slug` sets a short folder name. Use the script located beside this skill, including when called via a symlink. It creates a model, settings and notes, then prints the workshop location and exact draft command. It refuses collisions. Keep all build tools, the lockfile and the Python environment at the workshop root. Keep photos in `References/`, finished prints in `Print/`, previews in `Preview/` and intermediate files in `.build/` within that house. Preserve originals supplied outside the project.
4. Tell the user where the photo folder is. Offer an easy next step such as “I’ll look for current street and roof views. If you have a front or backyard photo, drop it in References. Tell me if you want a different era or a detail you especially remember.” Use the actual folder path. Continue work that does not depend on a reply.

## Reconstruct this house

- Inspect supplied photos, screenshots and corrections first. Use available public street views for the façade and aerial mapping or a municipal footprint for roof shapes and proportions. Respect any browsing limits and use a requested browser tab when specified. Record dates, links and disagreements in the project's README. Avoid sending private images to external services.
- Confirm the correct house from the street side, adjoining buildings, driveway and roof. Separate out neighboring structures. If interactive imagery is inaccessible, ask for a front photo or screenshot and, if useful, an overhead view. Provide a concrete framing hint. An unverified address alone cannot establish geometry. If there is no usable view, prepare the project and say exactly what is missing. Never present the starter as the real building.
- Work in street-facing coordinates. X increases to the viewer's right, Y toward the backyard, Z up from the build plate. Account for reversal in rear views. Measure wing widths, setbacks, roof ridges, valleys, chimney position, and porch depth from the plan. Use front and oblique images for story heights, window groups, trim, siding, stairs and recognizable landscaping. Use shared ratios to reconcile perspective. Distinguish observations from inferred or hidden faces.
- Replace the example geometry in `House.scad` with the actual design. Build the main volumes first, then the silhouette and signature details. Favor readable relief and continuous, overlapping solids. Bevel unsupported eaves and keep the base flat. Adapt gables, railings, house numbers and landscaping to this house. A chimney can hold the cord if its location and material around the opening permit it. Otherwise start with a ridge tab near the expected balance point. Preserve the source's suspension echo for hanging models.

## Review and finish

Run from the shared workshop root. Resolve the skill symlink and go up two directories from the skill folder to find the workshop. Use the selected house directory as the first argument, replacing `houses/lake-house` below. For a house outside this workshop, use its absolute path. The scripts use one pinned uv environment and installed desktop tools. Read [the build notes](references/build.md) for balance tuning, samples, camera settings and troubleshooting.

```sh
uv run --locked scripts/build.py houses/lake-house draft
uv run --locked scripts/build.py houses/lake-house projects --compare
uv run --locked scripts/build.py houses/lake-house all
```

- Inspect the actual images in the selected house's `.build/draft/`. Show a clear front or three-quarter preview early, mention specific uncertainties and invite useful corrections, especially roof placement, opening counts and unseen sides. Use the available question tool when a decision matters. Continue independent checks while waiting. Pause for review only when requested or evidence is inadequate. Record corrections and regenerate affected outputs.
- Review the slice, balance and actual images again after edits. The default project has no balance modifier. Tune independently for this house. If an application is unavailable, complete the possible outputs and identify what remains unverified.
- Update the house README with the final decisions, reference list, links, print settings, estimates and known limitations. Deliver the rendered preview, editable source, STL, P2S 3MF, Quick Look USDZ and Blender scene when available. Explain how to thread the hanger and open the 3MF as a project. Keep original photos local. Do not upload assets, send messages or initiate a print unless requested.
