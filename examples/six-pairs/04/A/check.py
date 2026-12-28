"""Decode every frame, verify the actual bitstream and save a 12-frame proof."""
import os,sys
from pathlib import Path
import subprocess,json,hashlib,zlib
from fractions import Fraction
import cv2
import numpy as np
cv2.setNumThreads(1)
os.chdir(Path(__file__).resolve().parent)
proof=[0,51,60,74,96,121,146,160,185,213,242,295]
def inspect(path='film.mp4'):
    args=['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',path]
    meta=json.loads(subprocess.check_output(args))
    assert len(meta['streams'])==1
    v=meta['streams'][0]
    assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p'
    assert (v['width'],v['height'])==(1200,1200)
    assert all(Fraction(v[k])==30 for k in ['avg_frame_rate','r_frame_rate'])
    assert int(v['nb_read_frames'])==int(v['nb_frames'])==300
    assert float(meta['format']['duration'])==float(v['duration'])==10.
    assert v['color_space']=='bt709'
    pts=subprocess.check_output(['ffprobe','-v','error','-show_entries','frame=best_effort_timestamp_time','-of','csv=p=0',path],text=True)
    pts=[float(a.split(',')[0]) for a in pts.splitlines() if a.strip() and a[0].isdigit()]
    assert len(pts)==300 and np.max(np.abs(np.arange(300)/30-pts))<.000001
    read=['ffmpeg','-nostdin','-v','error','-threads','2','-i',path,'-vf',
          'scale=in_color_matrix=bt709:in_range=tv:out_range=full','-pix_fmt','bgr24','-f','rawvideo','pipe:1']
    p=subprocess.Popen(read,stdout=subprocess.PIPE)
    crcs=set()
    board=np.empty((1080,1440,3),'uint8')
    small=[]
    diff=[];light=[];compared=[]
    for i in range(300):
        raw=p.stdout.read(3*1200**2)
        assert len(raw)==3*1200**2
        crcs.add(zlib.crc32(raw))
        a=np.frombuffer(raw,np.uint8).reshape(1200,1200,3)
        b=cv2.resize(a,(160,160),interpolation=cv2.INTER_AREA)
        if small:diff.append(float(cv2.absdiff(b,small[-1]).mean()))
        light.append(float(cv2.cvtColor(b,cv2.COLOR_BGR2GRAY).mean()))
        small.append(b)
        file=Path(f'keyframes/{i:03}.png')
        if file.exists():
            ref=cv2.imread(str(file))
            compared.append(float(cv2.absdiff(ref,a).mean()))
        if i in proof:
            y,x=divmod(proof.index(i),4)
            board[y*360:y*360+360,x*360:x*360+360]=cv2.resize(a,(360,360),interpolation=cv2.INTER_AREA)
    assert not p.stdout.read() and p.wait()==0 and len(crcs)==300
    assert min(light)>10 and max(light)<199 and min(diff)>.08
    assert compared and max(compared)<9
    cv2.imwrite('proof.png',board)
    if '--all' in sys.argv:
        Path('cache').mkdir(exist_ok=True)
        for f in range(0,300,60):
            s=np.stack(small[f:f+60]).reshape(6,10,160,160,3).transpose(0,2,1,3,4).reshape(960,1600,3)
            cv2.imwrite(f'cache/page{f//60}.jpg',s,[cv2.IMWRITE_JPEG_QUALITY,93])
    report={k:v.get(k) for k in ['codec_name','profile','pix_fmt','width','height','r_frame_rate','avg_frame_rate',
                                         'nb_frames','nb_read_frames','duration','color_space','color_primaries','color_transfer']}
    report.update({'stream_count':len(meta['streams']),'audio_streams':0,'distinct_frames':len(crcs),
                   'cfr_verified':True,'checked_pngs':len(compared),'maximum_png_mean_error_8bit':round(max(compared),4),
                   'mean_frame_brightness_range':[round(min(light),3),round(max(light),3)],
                   'between_frame_average_difference_range':[round(min(diff),3),round(max(diff),3)],
                   'bytes':Path(path).stat().st_size,'sha256':hashlib.sha256(Path(path).read_bytes()).hexdigest()})
    Path('check.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(json.dumps(report,indent=2))
if __name__=='__main__':inspect()
