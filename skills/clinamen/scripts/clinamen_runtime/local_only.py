"""Local-only model runtime. Never fetch code, weights, metrics or telemetry."""
import os
import sys

def deny_network(event, args):
    if event in {"socket.connect", "socket.getaddrinfo", "socket.sendto", "socket.sendmsg"}:
        raise PermissionError("Clinamen model workers are offline")

def offline():
    sys.addaudithook(deny_network)
    for var in ("HF_HUB_OFFLINE", "HF_HUB_DISABLE_TELEMETRY", "TRANSFORMERS_OFFLINE",
                "DO_NOT_TRACK", "DISABLE_TELEMETRY", "HF_HUB_DISABLE_PROGRESS_BARS",
                "WANDB_DISABLED", "BITSANDBYTES_NOWELCOME"):
        os.environ[var] = "1"
    os.environ["WANDB_MODE"] = "disabled"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    os.environ.setdefault("OMP_NUM_THREADS", "4")
