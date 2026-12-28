"""Read back the exported movie, check frame timing and build a silent visual index."""
import hashlib,json,subprocess
from pathlib import Path
import cv2
import numpy as np
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
movie=Path('film.mp4')
def readprobe(*args):
    return json.loads(subprocess.check_output(['ffprobe','-hide_banner','-v','error','-of','json',*args,str(movie)]))
probe=readprobe('-show_streams','-show_format')
assert len(probe['streams'])==1
v=probe['streams'][0]
assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'])==(1200,1200,'h264','yuv420p')
assert v['r_frame_rate']==v['avg_frame_rate']=='30/1'
assert float(probe['format']['duration'])==float(v['duration'])==10.
assert int(v['nb_frames'])==300
timing=readprobe('-show_entries','frame=best_effort_timestamp_time')
pts=np.array([float(x['best_effort_timestamp_time']) for x in timing['frames']])
assert len(pts)==300 and np.max(np.abs(pts-np.arange(300)/30))<.000002
details={'video':{k:v[k] for k in ('codec_name','width','height','pix_fmt','r_frame_rate','nb_frames','duration','color_space','bit_rate')},
         'size_bytes':movie.stat().st_size,'sha256':hashlib.sha256(movie.read_bytes()).hexdigest(),
         'has_audio':False,'timestamps_checked':len(pts)}
index=[]
prev=None
deltas=[]
quality={}
with subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-threads','1','-filter_threads','1','-i',str(movie),'-an','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE) as p:
    for i in range(300):
        raw=p.stdout.read(1200*1200*3)
        assert len(raw)==1200*1200*3
        f=np.frombuffer(raw,dtype=np.uint8).reshape((1200,1200,3))
        g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
        if prev is not None:
            deltas.append(round(float(cv2.mean(cv2.absdiff(prev,g))[0]),5))
        prev=g
        if i in (0,18,39,61,81,99,121,138,154,167,185,202,222,248,274,299):
            index.append(cv2.resize(f,(412,412),interpolation=cv2.INTER_AREA))
        ref=Path('frames')/('f%03d.png'%i)
        if ref.exists():
            reference=cv2.imread(str(ref),cv2.IMREAD_GRAYSCALE)
            quality[i]=round(float(cv2.PSNR(g,reference)),3)
    assert not p.stdout.read(1)
    assert p.wait()==0
assert len(quality)==10
assert min(deltas)>0
summary={'decoded_frames':300,'adjacent_luma_mad_min':min(deltas),'adjacent_luma_mad_max':max(deltas),
         'adjacent_luma_mad_peak_frame':deltas.index(max(deltas))+1,
         'decoded_vs_png_gray_psnr_db':quality}
details.update(summary)
sheet=np.vstack([np.hstack(index[i:i+4]) for i in range(0,16,4)])
cv2.imwrite('contact.jpg',sheet,[cv2.IMWRITE_JPEG_QUALITY,95])
Path('verification.json').write_text(json.dumps(details,indent=2),encoding='utf8')
print(json.dumps(details,indent=2))
