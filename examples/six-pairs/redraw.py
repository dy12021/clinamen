"""Replay one saved Clinamen drawing in a new directory, without downloading a model."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parents[1] / "skills" / "clinamen" / "scripts" / "film.py"
PROJECTS = {str(i): HERE / f"{i:02}" / "B" for i in range(1, 7)}
PROJECTS.update({key: HERE / "encore" / key for key in ("paper", "grid", "bubble")})
FILES = ("brief.json", "options.json", "selected.json", "film.json", "scene.js", "initial.json")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("example", choices=PROJECTS)
    p.add_argument("output", type=Path, help="a new or empty output folder")
    p.add_argument("--check", action="store_true", help="stop at the HTML player and the proof frames")
    args = p.parse_args()
    output = args.output.expanduser().resolve()
    if HERE in output.parents or output == HERE:
        p.error("Choose an output folder outside the example tree.")
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        p.error("Choose a new or empty folder. Existing files will be preserved.")
    src = PROJECTS[args.example]
    if not SCRIPT.is_file() or not all((src / name).is_file() for name in FILES):
        p.error("Extract the complete repository before running this script.")
    selected = json.loads((src / "selected.json").read_text(encoding="utf-8"))
    print("Drawing", args.example, "candidate", selected["index"], flush=True)
    output.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        shutil.copyfile(src / name, output / name)
    cmd = [sys.executable, "-B", "-X", "utf8", str(SCRIPT)]
    for step in (["proof"] if args.check else ["proof", "render"]):
        subprocess.run([*cmd, step, str(output)], check=True)
    print(output / ("index.html" if args.check else "film.mp4"))


if __name__ == "__main__":
    main()
