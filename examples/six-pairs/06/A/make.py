"""Render 300 frames, keep selected lossless stills, encode a silent 10 second film."""
import os
import sys
import json
import subprocess as sp
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import monotonic
from tempfile import TemporaryDirectory
from PIL import Image

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
STILLS = ROOT / "keyframes"
STILLS.mkdir(exist_ok=True)
N = 300
W = 1728
WORKERS = 3
KEEP = {0, 43, 87, 123, 168, 203, 227, 255, 286, 299}

def render(start, folder):
    args = [str(ROOT/"render.exe"), str(W), str(start), str(N), str(WORKERS), "3"]
    logpath = ROOT / f"progress{start}.log"
    with open(logpath, "w") as log, sp.Popen(args, stdout=sp.PIPE, stderr=log) as proc:
        for frame in range(start,N,WORKERS):
            raw = proc.stdout.read(W*W*3)
            if len(raw)!=W*W*3:
                raise RuntimeError(f"Cannot read frame {frame}. See {logpath}.")
            im=Image.frombytes("RGB",(W,W),raw).resize((1200,1200),Image.Resampling.LANCZOS)
            im.save(folder/f"{frame:03d}.bmp")
            if frame in KEEP:
                im.save(STILLS/f"{frame:03d}.png")
        if proc.wait()!=0:
            raise RuntimeError(f"Renderer failed. See {logpath}.")

def encode(folder):
    sp.run(["ffmpeg","-y","-v","warning","-framerate","30","-start_number","0",
        "-i",str(folder/"%03d.bmp"),"-frames:v",str(N),"-an","-vf",
        "scale=1200:1200:out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,setsar=1",
        "-c:v","libx264","-pix_fmt","yuv420p","-preset","slow","-threads","3","-crf","14",
        "-x264-params","aq-mode=3:aq-strength=0.84:keyint=90:min-keyint=30",
        "-color_primaries","bt709","-colorspace","bt709","-color_trc","bt709",
        "-movflags","+faststart","-map_metadata","-1","film.mp4"],check=True)

def verify():
    report=json.loads(sp.check_output(["ffprobe","-v","error","-count_frames",
        "-show_streams","-show_format","-of","json","film.mp4"]))
    assert len(report["streams"])==1
    s=report["streams"][0]
    assert (s["codec_type"],s["codec_name"],s["pix_fmt"])==("video","h264","yuv420p")
    assert (s["width"],s["height"],s["avg_frame_rate"],s["r_frame_rate"])==(1200,1200,"30/1","30/1")
    assert int(s["nb_read_frames"])==N and float(s["duration"])==10.0
    (ROOT/"ffprobe.json").write_text(json.dumps(report, indent=2),encoding="utf-8")

if __name__=="__main__":
    start=monotonic()
    with TemporaryDirectory(prefix="raster_",dir=ROOT) as d:
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            futures=[pool.submit(render,i,Path(d)) for i in range(WORKERS)]
            for f in futures:
                f.result()
        print(f"Geometry and rendering {monotonic()-start:.1f}s",flush=True)
        encode(Path(d))
        verify()
    print(f"Render, encoding and verification took {monotonic()-start:.1f}s",flush=True)
