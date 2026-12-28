"""Rebuild film.mp4 from the procedural renderer. No assets or network access."""
from __future__ import annotations
import json
import os
from pathlib import Path
import subprocess as sp
import time
import hashlib

BASE = Path(__file__).resolve().parent
os.chdir(BASE)
WIDTH = 2400
SHADOW = 3456
COUNT = 300
WORKERS = 4
RATE = 30
KEYS = (0, 55, 97, 134, 158, 188, 215, 269, 299)

def render():
    sp.run(["cmd.exe","/d","/c","compile.cmd"],check=True)
    temp=BASE/"film.assembling.mp4"
    args=[
        "ffmpeg","-y","-loglevel","error","-filter_threads","1",
        "-f","rawvideo","-pix_fmt","rgb24","-s",f"{WIDTH}x{WIDTH}","-r",str(RATE),
        "-i","pipe:0","-an","-sn","-dn","-frames:v",str(COUNT),
        "-vf","scale=1200:1200:flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-c:v","libx264","-threads","2","-preset","slow","-crf","14",
        "-g","60","-keyint_min","30","-pix_fmt","yuv420p","-color_range","tv",
        "-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",
        "-movflags","+faststart",str(temp)]
    start=time.monotonic()
    children=[]
    enc=None
    with open("render.log","wb") as log:
        try:
            enc=sp.Popen(args,stdin=sp.PIPE)
            for i in range(WORKERS):
                seq=map(str,range(i,COUNT,WORKERS))
                children.append(sp.Popen([str(BASE/"city.exe"),str(WIDTH),str(SHADOW),*seq],
                                        stdout=sp.PIPE,stderr=log))
            size=WIDTH*WIDTH*3
            for i in range(COUNT):
                data=children[i%WORKERS].stdout.read(size)
                if len(data)!=size:
                    raise RuntimeError(f"renderer stopped at frame {i}")
                enc.stdin.write(data)
                if not i%10 or i+1==COUNT:
                    print(f"{i+1:3d} / {COUNT}   {time.monotonic()-start:6.1f}s",flush=True)
            enc.stdin.close()
            for p in children:
                if p.wait():
                    raise RuntimeError("renderer exited with error")
            if enc.wait():
                raise RuntimeError("H.264 conversion failed")
            temp.replace(BASE/"film.mp4")
        finally:
            for p in [*children,enc]:
                if p and p.poll() is None:
                    p.kill()
                    p.wait()
    print(f"Done in {time.monotonic()-start:.1f}s")

if __name__=="__main__":
    render()
