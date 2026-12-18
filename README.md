# House ornaments

Local house projects live in `houses/`, which Git ignores. Each project has its own README with build instructions, print settings, balance estimates and reference notes. All projects use the same [build tools](scripts/) and Python environment at the workshop root.

## Make another house

Try **“Make a model of the house at [street, city, state].”** You can also ask **“Use $house-ornament for [address].”** Mention a particular year, special memories or a different printer if you like. The [agent guide](AGENTS.md) and [house-ornament skill](skills/house-ornament/SKILL.md) cover reference gathering, draft review, revisions and verified export.

Add photos to the new project's `References/` folder or tell the agent where they already are. A clear front photograph is especially helpful if street views are obstructed. Each project starts with an example shape, a P2S profile and no counterweight. The agent models the house from evidence and checks the balance from that house's own slice.

New ornaments use [both 1:220 and 1:160](skills/house-ornament/SKILL.md#measure-the-house-for-both-scales) by default. A house 11 m across prints 50.0 mm and 68.8 mm wide. The starter computes each width from the same measured span. The goal is to reproduce horizontal dimensions within 5% where the evidence allows. A known exterior measurement with clear endpoints helps check the aerial estimate. You can request a different scale or finished width. Existing projects keep their sizes.

## Multiple print sizes

Keep one editable OpenSCAD model per house. A request like “Make a second version at 60% of the 108 mm ornament” gives a finished width of 64.8 mm. The [skill](skills/house-ornament/SKILL.md#one-canonical-model-multiple-print-sizes) covers printable detail, cord clearance and independent checks for each size.

```sh
uv run --locked scripts/build.py houses/lake-house all --compare --width-mm 64.8
```

Use the same flag for drafts and individual tasks. This example writes to `Print/64.8mm/`, `Preview/64.8mm/` and `.build/64.8mm/`. With no width flag, a new house builds 1:220 in the primary folders and 1:160 in its own width folders. Earlier designs without a companion width keep their previous behavior. A standalone `render` uses one existing STL per call. Check older models for uniformly scaled hardware before resizing. Leave each finished 3MF at 100% in Bambu Studio.

The default is two walls and **6% Aligned Rectilinear**. Continuous ribs start on the five solid bottom layers, so no extra Gyroid base is needed for roof support. The builder [orients ribs up each broad roof slope](skills/house-ornament/references/build.md#roof-direction) and adds local direction modifiers for wings with different ridges. Check the sliced paths at roof junctions and test floor stiffness on the first print.

Set [wall loops and infill by width](skills/house-ornament/references/build.md#wall-loops-and-infill-by-width) in `ornament.json`. Existing explicit patterns take precedence, including Lightning with its optional reinforced base. Unspecified patterns use the new default on rebuild. Recheck weight and hanging balance before replacing earlier prints.

## Inside each house

| Location | Contents |
| --- | --- |
| `References/` | Original photographs, screenshots and other reference material |
| `Print/` | Bambu Studio projects, STL files and any optional print samples |
| `Preview/` | Renders, the Blender scene and the rotatable USDZ |
| `README.md`, `*.scad`, `ornament.json` | Project notes, editable geometry and house-specific settings |
| `.build/` | Intermediate files, draft previews and local slice checks |

## Build from the workshop root

Run the [shared builder](scripts/build.py) with the house directory followed by a task.

```sh
uv run --locked scripts/build.py houses/lake-house all --compare
```

The workshop's [pyproject.toml](pyproject.toml), [uv.lock](uv.lock) and [.python-version](.python-version) define one Python 3.13 environment in `.venv/`. The first run installs the locked packages, including Blender 5.3.1 as the `bpy` Python module. OpenSCAD with the Manifold backend and Bambu Studio with P2S profiles are separate desktop tools.

| Task | Result inside the selected house |
| --- | --- |
| `draft` | Three quick views in `.build/draft/`. Finished files stay untouched. |
| `meshes` | Checked STL files in `Print/` |
| `projects` | Meshes, P2S projects and local slicing checks. Add `--compare` to compare roof, base and balance modifiers with an unmodified slice. |
| `render` | Renders, Blender scene and USDZ in `Preview/` from the current STL |
| `all` | All finished print and preview files |

Changes to [scripts](scripts/) apply to every house on its next build. Each project's `ornament.json` selects its model, optional sample, camera settings and balance modifier. To work on another computer, bring the shared tools and environment files along with the house folder.

## Optional manual start

Run from the workshop root. Replace the sample address and short name. The starter refuses to overwrite an existing folder.

```sh
python3 skills/house-ornament/scripts/start.py "123 Example Street, Sample City, WI" --slug lake-house
uv run --locked scripts/build.py houses/lake-house draft
```

The installed skill links here from `~/.agents/skills/house-ornament`. If you move the workshop, update that link. The [starter assets](skills/house-ornament/assets/) provide only a generic SCAD model, a settings file, a project README template and local ignore rules. For houses stored elsewhere, pass the absolute house directory to the same builder.
