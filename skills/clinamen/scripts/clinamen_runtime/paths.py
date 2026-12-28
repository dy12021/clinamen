"""Portable local model paths and the published v1 adapter identity."""
import hashlib
import json
import os
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parents[1]
MODELS = SCRIPTS.parent / "models"
ADAPTER_SHA256 = "de6086b626189e9d48a11d8e285ba21ffcaba7f319425ec974b3aba849282192"
TEMPLATE_SHA256 = "1157a50c86745f51ecc16545426445c1dfbefe6abc0b0422bfad4f80c81c0407"


def model_dir(role):
    env = {"base": "CLINAMEN_BASE", "adapter": "CLINAMEN_ADAPTER", "judge": "CLINAMEN_JUDGE_BASE",
           "art": "CLINAMEN_ART", "bind": "CLINAMEN_BIND"}[role]
    return Path(os.getenv(env) or MODELS / role).expanduser().resolve()


def device():
    return os.getenv("CLINAMEN_DEVICE") or "cuda:0"


def interpreter():
    path = os.getenv("CLINAMEN_PYTHON")
    if path:
        return str(Path(path).expanduser().resolve())
    return sys.executable


def verify_adapter(adapter):
    # Normalize newlines so the template also matches on Git for Windows.
    template = Path(__file__).with_name("templates.py").read_text(encoding="utf-8")
    if hashlib.sha256(template.encode("utf-8")).hexdigest() != TEMPLATE_SHA256:
        raise ValueError("Unexpected Clinamen v1 template. Restore scripts/clinamen_runtime/templates.py.")
    weight = adapter / "adapter_model.safetensors"
    if hashlib.sha256(weight.read_bytes()).hexdigest() != ADAPTER_SHA256:
        raise ValueError(f"Clinamen v1 SHA-256 mismatch for {weight}. Check the model download.")
    cfg = json.loads((adapter / "adapter_config.json").read_text(encoding="utf-8-sig"))
    expected = {"peft_type": "LORA", "task_type": "CAUSAL_LM", "r": 8, "lora_alpha": 16, "bias": "none"}
    if (any(cfg.get(k) != v for k, v in expected.items()) or cfg.get("use_rslora")
            or cfg.get("use_dora") or cfg.get("rank_pattern") or cfg.get("alpha_pattern")):
        raise ValueError("Unexpected Clinamen v1 LoRA configuration")
