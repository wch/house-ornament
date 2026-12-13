# House ornaments

Each folder in [houses](houses/) holds the model, settings and outputs for one address. All houses use the same [build tools](scripts/) and Python environment at the workshop root. Open a house's README for its build instructions, print settings, balance estimates and reference notes.

## Make another house

Try **“Make a model of the house at [street, city, state].”** You can also ask **“Use $house-ornament for [address].”** Mention a particular year, special memories or a different printer if you like. The [agent guide](AGENTS.md) and [house-ornament skill](skills/house-ornament/SKILL.md) cover reference gathering, draft review, revisions and verified export.

Add photos to the new project's `References/` folder or tell the agent where they already are. A clear front photograph is especially helpful if street views are obstructed. Each project starts with an example shape, the P2S and 108 mm defaults, and no counterweight. The agent models the house from evidence and checks the balance from that house's own slice.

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
| `projects` | Meshes, P2S projects and local slicing checks. Add `--compare` to compare a balance modifier with uniform infill. |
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
