#!/usr/bin/env python3
"""Create a FastAPI project for one Kamal host. Requires Python 3.9+."""

import argparse
from pathlib import Path
import re


TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "template"
# An explicit file list keeps local secrets and build output out of generated apps.
FILES = (
    ".dockerignore", ".gitignore", ".kamal/secrets.example", ".python-version",
    "Dockerfile", "README.md", "pyproject.toml", "uv.lock",
    "app/__init__.py", "app/main.py", "tests/test_app.py",
    "config/deploy.yml", "config/target.rb",
    "bin/check", "bin/configure", "bin/deploy", "bin/smoke",
)


def prepare(name: str) -> dict[str, bytes]:
    files = {}
    for rel in FILES:
        source = TEMPLATE / rel
        if source.resolve() != source or not source.is_file():
            raise ValueError(f"Missing or linked template file: {rel}")
        data = source.read_bytes()
        if rel in ("pyproject.toml", "uv.lock"):
            key = b'name = "fastapi-kamal"'
            if data.count(key) != 1:
                raise ValueError(f"Expected one project name in {rel}")
            data = data.replace(key, f'name = "{name}"'.encode())
        files[rel] = data
    return files


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="Empty or new directory")
    parser.add_argument("--name", help="Project name (defaults to the normalized folder name)")
    args = parser.parse_args()
    dest = args.destination.expanduser()
    if dest.is_symlink():
        parser.error("The destination cannot be a symbolic link.")
    dest = dest.resolve()
    if dest == TEMPLATE or TEMPLATE in dest.parents or ".git" in dest.parts:
        parser.error("Choose a directory outside the template and Git metadata.")
    if dest.exists() and (not dest.is_dir() or any(p.name != ".git" for p in dest.iterdir())):
        parser.error("Destination is not empty. Use a new directory.")
    name = args.name if args.name is not None else re.sub(r"[-_. ]+", "-", dest.name.lower())
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", name) or len(name) > 63:
        parser.error("Set --name to at most 63 lowercase letters, digits and internal hyphens, starting with a letter.")
    try:
        files = prepare(name)
        dest.mkdir(parents=True, exist_ok=True)
        for rel, data in files.items():
            target = dest / rel
            target.parent.mkdir(exist_ok=True)
            if target.parent.is_symlink():
                raise ValueError(f"Refusing a linked directory: {target.parent}")
            with target.open("xb") as out:
                out.write(data)
            target.chmod(0o755 if rel.startswith("bin/") else 0o644)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Created {name} in {dest} ({len(files)} files).")
    print("Run bin/check in the project. No server contacted.")


if __name__ == "__main__":
    main()
