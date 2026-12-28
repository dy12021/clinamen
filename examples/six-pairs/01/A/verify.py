"""Decode the entire MP4, check its delivery contract, save a chronological overview."""
from pathlib import Path
from subprocess import check_output
import json
import cv2
import numpy as np
cv2.setNumThreads(1)
source=Path('film.mp4')
meta=json.loads(check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(source)]))
assert len(meta['streams'])==1
s=meta['streams'][0]
assert (s['codec_name'],s['pix_fmt'],s['width'],s['height'])==('h264','yuv420p',1200,1200)
assert s['avg_frame_rate']=='30/1' and s['r_frame_rate']=='30/1' and int(s['nb_read_frames'])==300
assert float(s['duration'])==10. and float(meta['format']['duration'])==10.
print('H.264 1200 x 1200, yuv420p, 30 fps, 300 frames, 10 seconds, no audio',source.stat().st_size,'bytes')
print('Color',s['color_space'],s['color_range'])
cap=cv2.VideoCapture(str(source))
sample=[0,31,43,55,68,81,94,107,120,133,146,159,172,185,198,211,224,237,250,263,276,285,293,299]
prev=None;means=[];diffs=[];sheet=[]
for i in range(300):
    ok,frame=cap.read()
    assert ok and frame.shape==(1200,1200,3),i
    if i in sample:sheet.append(cv2.resize(frame,(336,336),interpolation=cv2.INTER_AREA))
    small=cv2.cvtColor(cv2.resize(frame,(600,600),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    assert all(x.max()>2 for x in (small[:,0],small[:,-1],small[0],small[-1]))
    means.append(float(small.mean()))
    if prev is not None:diffs.append(float(cv2.absdiff(small,prev).mean()))
    prev=small
assert not cap.read()[0]
cap.release()
assert min(diffs)>0
print('Brightness range',np.round([min(means),max(means)],3))
print('Adjacent frame mean absolute differences',np.round(np.percentile(diffs,[0,25,50,75,100]),3))
print('Largest changes at frames',np.argsort(diffs)[::-1][:12]+1)
cv2.imwrite('overview.jpg',np.vstack([np.hstack(sheet[i:i+4]) for i in range(0,len(sheet),4)]),[1,95])
