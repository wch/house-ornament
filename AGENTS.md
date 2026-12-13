# House ornaments

When the user asks to model a house at an address in this workspace, use the **house-ornament** skill. Read [the local instructions](skills/house-ornament/SKILL.md) if the skill is absent from the session list. An address with a city and state or equivalent locality is enough to start. Guide the user through reference gathering, a visual review, and a printable result. Do the research and builds for them.

- For a new address, look for an existing match in `houses/` first. Run `python3 skills/house-ornament/scripts/start.py "address and locality"` from this directory for a new model. Use its printed folder as the target of the shared builder. Point the user to its `References/` folder. Keep supplied originals intact if collecting copies from elsewhere.
- When gathering address references, check **both Google Maps and Apple Maps**. Compare street and aerial views as described in the skill. Record what each service showed or why it was unavailable in the house README. Respect browsing limits and continue with other evidence if coverage is missing.
- For a revision, read that house's README, source, settings and latest previews. Keep owner corrections across turns. Add a relative link to the house in the workshop README when it is ready. Ask which house only if the context leaves a real ambiguity.
- From the workshop root, run `uv run --locked scripts/build.py houses/<slug> draft` for drafts or `uv run --locked scripts/build.py houses/<slug> all --compare` for delivery. Keep references, SCAD, settings, notes and all output inside the selected house. Finished files belong in `Print/` and `Preview/`, intermediates in `.build/`. Keep the workshop root free of house-specific files.
- Defaults for new ornaments are current appearance, 108 mm width, a one-piece hanging model in single-color PLA and a Bambu P2S with a 0.4 mm nozzle. Honor the user's changes. Print quality and hanging balance are estimates until a physical test.
- Keep a single `pyproject.toml`, `uv.lock`, `.python-version`, `.venv/` and `scripts/` at the workshop root. Edit the shared tools there. The starter assets in `skills/house-ornament/assets/` contain house-specific files only. Run `python3 -m unittest discover -s tests` and test a fresh project in a temporary directory when changing the workflow. Verify changes to house-specific behavior on a scratch copy.
- The deliverable is local. Never start a print or publish an address, photo or project unless the user requests it.

## Improve the workflow

When an issue, workaround or owner correction reveals a gap that could affect other houses, suggest a concrete change to the user at review, delivery or a blocker. Explain what happened and how the change would help. Keep house-specific decisions in that house's README. Once the user approves a workflow change, update the relevant guidance here or in the [skill](skills/house-ornament/SKILL.md), keep them consistent and run the workflow checks above.
