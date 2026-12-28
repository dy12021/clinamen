"""Recreate the included original animation examples with no LLM and no network."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent / "skills" / "clinamen"
sys.path.insert(0, str(SKILL / "scripts"))
from clinamen_film import start, stage, accept
from clinamen_film.render import run


def reproduce(example, output, check=False):
    directory = HERE / example
    if example == "fan":
        start(output, "折扇徐徐展开，扇面上露出一轮落日。", width=960, height=540, seconds=6, fps=24,
              plan=directory / "options.json", choice=1)
        candidate = stage(output, directory / "material.json", sheet=True)
        trusted = SKILL / "scripts" / "clinamen_film" / "sheet.js"
    else:
        start(output, "风吹过稻田，一只白鹭贴着水面飞远了。", seconds=16, fps=30,
              plan=directory / "options.json", choice=4)
        trusted = directory / "scene.js"
        candidate = stage(output, trusted, layout=directory / "layout.json")
    actual = (Path(candidate["path"]) / "scene.js").read_text("utf8")
    if actual.rstrip() != trusted.read_text("utf8").rstrip():
        raise ValueError("Unexpected source code in local example")
    accept(output, candidate["candidate"])
    return run(output, "proof" if check else "render")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("example", choices=["fan", "heron"])
    parser.add_argument("output", type=Path, help="New empty directory")
    parser.add_argument("--check", action="store_true", help="Only build a viewer and check key frames")
    args = parser.parse_args()
    print(json.dumps(reproduce(args.example, args.output, args.check), ensure_ascii=False, indent=2))
