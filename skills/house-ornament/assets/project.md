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

## Scale and measurements

Build **1:220 and 1:160** unless a specific size is requested. Aim for horizontal dimensions within 5% where the evidence allows. Replace the fictional starter measurement before modeling this house.

| Item | Evidence or calculation |
| --- | --- |
| Real span and endpoints | Pending. Identify eaves, walls or another measured span. |
| Source and calibration | Link a measurement, plan or calibrated county aerial. Record date and units per pixel or scale bar. |
| Independent check | Compare the same endpoints and check depth where possible. Explain discrepancies over 5%. |
| Finished width | Real span in mm ÷ scale denominator × reference width ÷ matching reference span. Calculate separately for 220 and 160, then round each to 0.1 mm. |
| Uncertainty | Note any provisional estimates, uncertain heights and print-driven exceptions. |

## Decisions and revisions

Record the chosen era, distinctive features, approximations, owner corrections and any print-driven changes here. Update the status as the model develops.

## Build and review

Keep one editable [House.scad](House.scad) for every size. Model with the street at negative Y. Set `real_span_m` and `reference_span`. Keep the `companion_width_mm` echo for the automatic second size. For a single print set `build_both = false` and change `scale_denominator` or set `width_mm` directly. Keep the reference width fixed. Scale the architecture, give fine details printable minimums and keep the hanger and cord passage in physical millimetres. Use [ornament.json](ornament.json) for print and preview settings.

Run from the shared workshop root with uv, a Manifold-enabled OpenSCAD and Bambu Studio installed.

```sh
uv run --locked scripts/build.py {{house_path}} draft
uv run --locked scripts/build.py {{house_path}} projects --compare
uv run --locked scripts/build.py {{house_path}} all --compare
```

These commands build both scales automatically. The primary folders hold 1:220 and the width subfolders hold 1:160. A width flag selects only one size. Draft views and logs stay in `.build/`. The final build writes [Print](Print/) and [Preview](Preview/). It uses the locked Blender Python module for the images and keeps Bambu Studio data local to the build. It never sends a job to a printer. Rebuild after changing the design. Preserve any manually edited outputs under new names.

For an additional size, pass its finished width in millimetres to each command. For example, 60% of a 108 mm print is 64.8 mm.

```sh
uv run --locked scripts/build.py {{house_path}} draft --width-mm 64.8
uv run --locked scripts/build.py {{house_path}} all --compare --width-mm 64.8
```

This example uses `.build/64.8mm/`, `Print/64.8mm/` and `Preview/64.8mm/`. Check each requested size separately. After edits, rebuild affected sizes or mark them outdated.

## Printing

The starting profile uses a Bambu P2S with a 0.4 mm nozzle, PLA Basic, textured PEI, a 0.20 mm first layer and 0.12 mm layers thereafter. It uses two walls, five solid top and bottom layers, **6% Aligned Rectilinear** and no supports. The ribs start directly on the solid floor. Check floor flex on the first print.

Save per-size overrides in [ornament.json](ornament.json) under `print_by_width_mm`. Leave `infill_direction` unset for automatic directions. Explicit Lightning adds 20% Gyroid in the bottom 3 mm unless overridden. Open the 3MF as a project in its saved orientation. Verify **Global → Strength**, **Objects**, any base transition and the sliced paths.

For each size, record each roof region, ridge and rib directions, sampled layer heights, largest gap between rib contacts and any unresolved spans. Ribs should run uphill across long roof passes. Check automatic direction changes at hips and intersecting wings, and inspect small dormers separately.

Leave each finished project at **100%** in the slicer. Inspect the actual slice for missing details or closed gaps. Record the cord placement, per-size simplifications and any untested bridges. Check one physical print before making multiples.

| Finished width | Dimensions, W × D × H | Print and preview links | Material and time | Cord clearance and balance | Status |
| --- | --- | --- | --- | --- | --- |
| 1:220 · pending measurement | | | | | Starter only |
| 1:160 · pending measurement | | | | | Starter only |
