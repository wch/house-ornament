# House ornament

**Target** — {{address}}

**Status** — Starter only. The source contains a generic test shape pending reconstruction.

## Reference record

Put original photos, map screenshots and useful listing views in [References](References/). Keep the exact address and reference images local unless sharing is requested.

Save and reopen street and aerial screenshots from each service in `References/`. Include useful 3D and historical views. Replace the pending entries below with relative links to the images, source URLs, viewing directions and findings. Record the date checked separately from any imagery dates shown. Explain missing coverage or capture limits.

| Address search | Street screenshots and findings | Aerial and 3D screenshots and findings |
| --- | --- | --- |
| [Google Maps](https://www.google.com/maps/search/?api=1&query={{map_query}}) | Street View pending | Satellite and 3D Globe view pending |
| [Apple Maps](https://maps.apple.com/search?query={{map_query}}) | Look Around pending | Satellite and 3D pending |

**Public real estate listings** — Search pending. Check the full address on sites such as Redfin and Zillow. Verify the building against both maps. Link the property page and saved exterior views, record the date checked, listing or sale date and photo date if known, and flag possible renovations. Note if no usable listing was available.

Compare the evidence below, including any disagreements and how they were resolved.

| View | Source and date | Confirmed details and open questions |
| --- | --- | --- |
| Street | | |
| Roof and footprint | | |
| Left and right ends | | |
| Backyard | | |

## Decisions and revisions

Record the chosen era, distinctive features, approximations, owner corrections and any print-driven changes here. Update the status as the model develops.

## Build and review

Keep one editable [House.scad](House.scad) for every size. Model in millimetres with the street at negative Y. Keep the reference width fixed and use `width_mm` for the primary print width, initially 108 mm. Scale the architecture, give fine details printable minimums and keep the hanger and cord passage in physical millimetres. Use [ornament.json](ornament.json) for print and preview settings.

Run from the shared workshop root with uv, a Manifold-enabled OpenSCAD and Bambu Studio installed.

```sh
uv run --locked scripts/build.py {{house_path}} draft
uv run --locked scripts/build.py {{house_path}} projects --compare
uv run --locked scripts/build.py {{house_path}} all --compare
```

Draft views and logs stay in `.build/`. The final build writes [Print](Print/) and [Preview](Preview/). It uses the locked Blender Python module for the images and keeps Bambu Studio data local to the build. It never sends a job to a printer. Rebuild after changing the design. Preserve any manually edited outputs under new names.

For an additional size, pass its finished width in millimetres to each command. For example, 60% of a 108 mm print is 64.8 mm.

```sh
uv run --locked scripts/build.py {{house_path}} draft --width-mm 64.8
uv run --locked scripts/build.py {{house_path}} all --compare --width-mm 64.8
```

This example uses `.build/64.8mm/`, `Print/64.8mm/` and `Preview/64.8mm/`. Check each requested size separately. After edits, rebuild affected sizes or mark them outdated.

## Printing

Save size-specific settings in [ornament.json](ornament.json). For example, setting `"print_by_width_mm": {"64.8": {"wall_loops": 4, "infill_percent": 15, "infill_pattern": "lightning"}}` changes only the 64.8 mm version. Rebuild that width, verify **Global → Strength** in Bambu Studio and recheck the balance.

The starting profile is a Bambu P2S with a 0.4 mm nozzle, PLA Basic, a textured PEI plate, 0.12 mm layers after a 0.20 mm first layer, two walls, five top and bottom layers, 7% Gyroid and no supports. Verify the actual printer and material. Open the 3MF as a project to preserve any balance modifier.

Leave each finished project at **100%** in the slicer. Inspect the actual slice for missing details or closed gaps. Record the cord placement, per-size simplifications and any untested bridges. Check one physical print before making multiples.

| Finished width | Dimensions, W × D × H | Print and preview links | Material and time | Cord clearance and balance | Status |
| --- | --- | --- | --- | --- | --- |
| 108 mm default | | | | | Starter only |
