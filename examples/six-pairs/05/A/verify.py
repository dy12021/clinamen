"""Decode the final delivery, retain lossless samples, check timing and continuity."""
import hashlib
from pathlib import Path
import subprocess as sp
import json

import numpy as np
from PIL import Image
from render import BASE,COUNT,KEYS,RATE

src=BASE/"film.mp4"
info=json.loads(sp.check_output(["ffprobe","-v","error","-show_streams","-show_format","-print_format","json",str(src)]))
assert len(info["streams"])==1
st=info["streams"][0]
assert (st["codec_type"],st["codec_name"],st["pix_fmt"],st["width"],st["height"])==("video","h264","yuv420p",1200,1200)
assert st["avg_frame_rate"]==st["r_frame_rate"]==f"{RATE}/1"
assert int(st["nb_frames"])==COUNT
assert abs(float(st["duration"])-COUNT/RATE)<1.e-5
assert abs(float(info["format"]["duration"])-COUNT/RATE)<1.e-5
times=json.loads(sp.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_entries","frame=pts_time","-of","json",str(src)]))
pts=np.array([float(a['pts_time']) for a in times['frames']])
assert len(pts)==COUNT and np.max(np.abs(pts-np.arange(COUNT)/RATE))<1.e-6

keys=BASE/"keyframes"
keys.mkdir(exist_ok=True)
sheet=Image.new('RGB',(1440,1440))
frames=[]
previous=None
differences=[]
brightness=[]
seen=set()
p=sp.Popen(["ffmpeg","-loglevel","error","-xerror","-threads","2","-i",str(src),"-filter_threads","1","-pix_fmt","rgb24","-f","rawvideo","pipe:1"],stdout=sp.PIPE)
for i in range(COUNT):
    data=p.stdout.read(1200*1200*3)
    assert len(data)==1200*1200*3
    seen.add(hashlib.blake2b(data,digest_size=12).hexdigest())
    if i in KEYS:
        img=Image.frombytes("RGB",(1200,1200),data)
        img.save(keys/f"{i:03d}.png",compress_level=4)
        k=KEYS.index(i)
        sheet.paste(img.resize((480,480),Image.Resampling.LANCZOS),((k%3)*480,(k//3)*480))
    samples=np.frombuffer(data,dtype=np.uint8).reshape(1200,1200,3)[::3,::3,:].astype('float32')
    if previous is not None:
        differences.append(float(np.abs(samples-previous).mean()))
    brightness.append(float(samples.mean()))
    previous=samples
assert p.stdout.read(1)==b"" and p.wait()==0
assert len(seen)==COUNT
sheet.save(BASE/"contact.jpg",quality=96,subsampling=0)
peak=int(np.argmax(differences))
stats={"file":src.name,"bytes":src.stat().st_size,"sha256":hashlib.sha256(src.read_bytes()).hexdigest(),
       "stream":{k:st[k] for k in ['codec_name','profile','width','height','pix_fmt','avg_frame_rate','duration','nb_frames','color_space','color_range']},
       "audio_streams":0,"decoded_distinct_frames":len(seen),"timestamp_max_error_s":float(np.max(np.abs(pts-np.arange(COUNT)/RATE))),
       "mean_abs_rgb_delta_8bit":{"min":min(differences),"median":float(np.median(differences)),"max":max(differences),"peak_transition":[peak,peak+1]},
       "mean_brightness_range_8bit":[min(brightness),max(brightness)],"keyframes":KEYS}
report=json.dumps(stats,indent=2)
(BASE/"quality.json").write_text(report,encoding='utf-8')
print(report)
