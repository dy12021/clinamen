"""Validate installed Code2Video resources without touching the network."""
import hashlib
import json
from pathlib import Path

from .paths import model_dir, verify_adapter

ROOT = Path(__file__).resolve().parent
CHECKS = json.loads((ROOT / "code2video.json").read_text("utf-8"))
RELEASE = "https://github.com/dy12021/clinamen/releases/download/v2.0.0"


def verify_template(version):
    if version not in {CHECKS[role]["template"] for role in ("art", "bind", "frame", "impression02", "structure01", "prompt", "review")}:
        raise ValueError("Code2Video template not supported")
    for name, expected in CHECKS["templates"].items():
        text = (ROOT / name).read_text("utf-8")
        if hashlib.sha256(text.encode()).hexdigest() != expected:
            raise ValueError(f"Unexpected Code2Video prompt template: {name}")


def check_local(*, draw=True, art=True, bind=True):
    """Check every small input and shard length. fetch_models --check hashes full model files."""
    roles = ["judge"] + (["art"] if art else []) + (["bind"] if bind else [])
    if draw:
        verify_adapter(model_dir("adapter"))
        if not (model_dir("base") / "config.json").is_file():
            raise FileNotFoundError("Missing cue backbone. Use scripts/fetch_models.py --code2video")
    for role in roles:
        info = CHECKS[role]
        if role != "judge":
            verify_template(info["template"])
        for name, (size, expected) in info["files"].items():
            file = model_dir(role) / name
            if not file.is_file() or file.stat().st_size != size:
                raise FileNotFoundError(f"Missing or incomplete {file}. Run scripts/fetch_models.py --code2video")
            if size < 64 << 20 and hashlib.sha256(file.read_bytes()).hexdigest() != expected:
                raise ValueError(f"Code2Video file differs from release: {file}")
