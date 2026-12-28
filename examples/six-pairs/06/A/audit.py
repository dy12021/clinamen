"""Independently check the decoded presentation timestamps and image sequence."""
import hashlib
import json
from fractions import Fraction
from pathlib import Path
import subprocess as sp
import sys
import numpy as np
from PIL import Image

root=Path(__file__).resolve().parent
film=root/sys.argv[1] if len(sys.argv)>1 else root/'film.mp4'
count=int(sys.argv[2]) if len(sys.argv)>2 else 300
probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_frames','-show_streams',
    '-show_entries','frame=best_effort_timestamp,pkt_duration,duration:stream=codec_name,pix_fmt,width,height,time_base,r_frame_rate,avg_frame_rate,nb_frames,duration_ts',
    '-of','json',str(film)]))
assert len(probe['streams'])==1
s=probe['streams'][0]
assert s['codec_name']=='h264' and s['width']==s['height']==1200 and s['pix_fmt']=='yuv420p'
assert s['r_frame_rate']==s['avg_frame_rate']=='30/1'
assert int(s['nb_frames'])==len(probe['frames'])==count
tb=Fraction(s['time_base'])
assert int(s['duration_ts'])*tb==Fraction(count,30)
for i,f in enumerate(probe['frames']):
    assert int(f['best_effort_timestamp'])*tb==Fraction(i,30)
    assert int(f.get('duration',f.get('pkt_duration')))*tb==Fraction(1,30)
checksums=set()
diffs=[]
brightness=[]
colour_deltas={}
previous=None
thumbs=[]
with sp.Popen(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(film),'-an',
    '-pix_fmt','rgb24','-filter_threads','1','-f','rawvideo','-'], stdout=sp.PIPE) as dec:
    for i in range(count):
        buf=dec.stdout.read(1200*1200*3)
        assert len(buf)==1200*1200*3
        checksums.add(hashlib.sha256(buf).digest())
        im=Image.frombytes("RGB",(1200,1200),buf)
        if i in (0,28,49,63,78,93,106,121,142,158,173,189,215,237,259,299):
            thumbs.append(im.resize((320,320),Image.Resampling.LANCZOS))
        a=np.asarray(im.resize((240,240),Image.Resampling.BOX)).astype('int16')
        brightness.append(float(a.mean()))
        if previous is not None:
            diffs.append(float(np.abs(a-previous).mean()))
        previous=a
        path=root/'keyframes'/f'{i:03d}.png'
        if path.exists():
            ref=np.asarray(Image.open(path),dtype='int16')
            delta=np.asarray(im,dtype='int16')-ref
            colour_deltas[i]=round(float(np.abs(delta).mean()),3)
    assert not dec.stdout.read(1)
    assert dec.wait()==0
assert len(checksums)==count
ret={'frame_count':count,'distinct_decoded_RGB_frames':len(checksums),'PTS_interval_seconds':'1/30',
    'duration_seconds':float(tb*int(s['duration_ts'])),'brightness_range':[min(brightness),max(brightness)],
    'adjacent_frame_MAD_range_at_240px':[min(diffs),max(diffs)],
    'max_frame_difference_at':int(np.argmax(diffs))+1,
    'keyframe_RGB_mean_absolute_difference_after_H264':colour_deltas,
    'mp4_sha256':hashlib.sha256(film.read_bytes()).hexdigest()}
print(json.dumps(ret,indent=2))
if count==300:
    (root/'quality.json').write_text(json.dumps(ret,indent=2),encoding='utf-8')
    grid=Image.new("RGB",(1280,1280))
    for k,thumb in enumerate(thumbs):
        grid.paste(thumb,(320*(k%4),320*(k//4)))
    grid.save(root/'sequence.jpg',quality=95,subsampling=0)
