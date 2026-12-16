"""Create a house folder that uses the shared ornament workshop."""
import argparse
from pathlib import Path
import re
import shlex
import shutil
import unicodedata
from urllib.parse import quote

ASSETS = Path(__file__).resolve().parents[1] / "assets"
WORKSHOP = ASSETS.parents[2]
PROJECT_FILES = ("House.scad", "ornament.json", ".gitignore")


def build_target(folder):
    """Use a portable relative path within the workshop, absolute elsewhere."""
    try:
        folder = folder.relative_to(WORKSHOP)
    except ValueError:
        pass
    return shlex.quote(str(folder))


def default_parent():
    """Keep houses side by side when starting from an existing project."""
    here = Path.cwd()
    if here.name == "houses":
        return here
    for folder in (here, *here.parents):
        if folder.parent.name == "houses" and (folder / "ornament.json").is_file():
            return folder.parent
    return here / "houses"


def slugify(address):
    plain = unicodedata.normalize("NFKD", address).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", plain.lower())[:80].strip("-")


def start(address, parent, slug=None):
    address = " ".join(address.split())
    if not address:
        raise ValueError("Supply the address or a recognizable house name.")
    slug = slug if slug is not None else slugify(address)
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or len(slug) > 80:
        raise ValueError("Choose --slug with up to 80 lowercase letters, digits and single hyphens.")
    dest = parent.expanduser().resolve() / slug
    for path in PROJECT_FILES:
        if not (ASSETS / path).is_file():
            raise FileNotFoundError(f"Missing project template file {ASSETS / path}")
    guide = (ASSETS / "project.md").read_text(encoding="utf-8")
    guide = guide.replace("{{map_query}}", quote(address, safe=""))
    guide = guide.replace("{{house_path}}", build_target(dest))
    dest.mkdir(parents=True, exist_ok=False)
    for sub in ("References", "Print", "Preview"):
        (dest / sub).mkdir()
    for path in PROJECT_FILES:
        shutil.copyfile(ASSETS / path, dest / path)
    (dest / "README.md").write_text(guide.replace("{{address}}", address), encoding="utf-8")
    return dest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("address", help="Full address with locality, or a house name")
    parser.add_argument("--parent", type=Path, default=default_parent())
    parser.add_argument("--slug", help="Optional short folder name, such as lake-cottage")
    args = parser.parse_args()
    try:
        folder = start(args.address, args.parent, args.slug)
    except FileExistsError as exc:
        parser.error(f"{exc.filename} exists. Resume it or choose a distinct --slug. No files changed.")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"New project at {folder}\nPhoto folder at {folder / 'References'}")
    print("The example shape is for testing. Replace its fictional span with a measured one. The default build produces both 1:220 and 1:160.")
    print(f"Build from {WORKSHOP}\nuv run --locked scripts/build.py {build_target(folder)} draft")


if __name__ == "__main__":
    main()
