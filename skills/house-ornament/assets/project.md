# House ornament

**Target** — {{address}}

**Status** — Starter only. The source contains a generic test shape pending reconstruction.

## Reference record

Put original photos and map screenshots in [References](References/). Keep the exact address and reference images local unless sharing is requested.

Check both maps. Record the views inspected, imagery dates if shown, and any access or coverage gaps. Link to the specific views when possible.

| Address search | Street-level findings | Aerial and 3D findings |
| --- | --- | --- |
| [Google Maps](https://www.google.com/maps/search/?api=1&query={{map_query}}) | Street View pending | Pending |
| [Apple Maps](https://maps.apple.com/search?query={{map_query}}) | Look Around pending | Pending |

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

Edit [House.scad](House.scad) in millimetres with the street at negative Y. Use [ornament.json](ornament.json) for optional print and preview settings. The default is a 108 mm wide hanging ornament. Run these commands from the shared workshop root with uv, a Manifold-enabled OpenSCAD and Bambu Studio installed.

```sh
uv run --locked scripts/build.py {{house_path}} draft
uv run --locked scripts/build.py {{house_path}} projects --compare
uv run --locked scripts/build.py {{house_path}} all
```

Draft views and logs stay in `.build/`. The final build writes [Print](Print/) and [Preview](Preview/). It uses the locked Blender Python module for the images and keeps Bambu Studio data local to the build. It never sends a job to a printer. Rebuild after changing the design. Preserve any manually edited outputs under new names.

## Printing

The starting profile is a Bambu P2S with a 0.4 mm nozzle, PLA Basic, a textured PEI plate, 0.12 mm layers after a 0.20 mm first layer, two walls, five top and bottom layers, 7% Gyroid and no supports. Verify the actual printer and material. Open the 3MF as a project to preserve any balance modifier.

Record final file links, size, slicer estimates, balance, cord placement and any untested bridges here. Check one physical print before making multiples.
