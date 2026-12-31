"""Run the pixel model in an isolated process and release its memory afterwards."""
from pathlib import Path
import json, os, subprocess
from .paths import interpreter, SCRIPTS

def launch(payload, trace=None):
    path=Path(trace) if trace else None
    if path and path.exists(): raise FileExistsError(path)
    child=subprocess.run([interpreter(), "-B", "-X", "utf8", "-m", "clinamen_runtime.screen"],
        cwd=SCRIPTS, input=json.dumps(payload,allow_nan=False).encode(),capture_output=True,
        env={**os.environ,"HF_HUB_OFFLINE":"1","HF_DEACTIVATE_ASYNC_LOAD":"1"},
        timeout=float(os.getenv("CLINAMEN_VISION_TIMEOUT","1800")),
        creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    if child.returncode:raise RuntimeError(child.stderr.decode("utf8","replace")[-2000:])
    result=json.loads(child.stdout.decode("utf8").splitlines()[-1])
    if path:
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("x",encoding="utf8") as f:
            json.dump(result,f,ensure_ascii=False,indent=2,allow_nan=False)
    return result
