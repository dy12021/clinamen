"""Quick single-exposure previews without the final three-sample shutter."""
import subprocess as sp
import sys
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parent
if len(sys.argv)<3:
    raise SystemExit("Use python check.py 1200 0 87 168 255 299")
w = int(sys.argv[1])
for frame in map(int, sys.argv[2:]):
    if not 0 <= frame < 300:
        raise SystemExit("Frame numbers must be 0 to 299.")
    raw = sp.check_output([str(root/"render.exe"),str(w),str(frame),str(frame+1)])
    im = Image.frombytes("RGB",(w,w),raw)
    if w>1200:
        im = im.resize((1200,1200),Image.Resampling.LANCZOS)
    im.save(root/f"preview{frame:03}.png")
