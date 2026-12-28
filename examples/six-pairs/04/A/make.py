"""Render ten seconds, or named frame numbers for art direction.
Usage: python make.py --preview 0 72 149 186 295
       python make.py --movie --workers 2
"""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS','NUMBA_NUM_THREADS'):
    os.environ[key]='1'
import sys,subprocess,time,argparse
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from collections import deque
import cv2
import numpy as np
from numba import njit
import math
import motion,paint,optics,garden,sparks
cv2.setNumThreads(1)
KEYS=[0,31,54,59,63,75,94,115,131,145,157,168,185,200,217,243,265,295,299]
def smaller(img,w):return cv2.resize(img,(w,w),interpolation=cv2.INTER_AREA)
@njit(cache=True,fastmath=True)
def film(rgb,smallBloom,bigBloom,grain,f):
    out=np.empty((1200,1200,3),'uint8')
    for y in range(1200):
        for x in range(1200):
            dx=(x-600)*.00145;dy=(y-600)*.00145
            d=dx*dx+dy*dy
            v=1.-.108*d*d
            n=grain[(y+31*f)%1200,(x+91*f)%1200]
            for i in range(3):
                a=(rgb[y,x,i]+smallBloom[y,x,i]*.352+bigBloom[y,x,i]*.20)*v
                a=max(0.,a-.66)
                if a>191.:
                    a=191.+64.*(1-math.exp((191.-a)/68.))
                out[y,x,2-i]=min(255,max(0,int(a+n*1.22+.5)))
    return out
def shutter(f,preview):
    if preview:return 1680,np.array([0.]),0.
    if f<31:return 2220,np.array([-.078,.078]),.156
    if f<45:n=3;w=1860;dt=.38
    elif f<68:n=6;w=1630;dt=.36
    elif f<87:n=4;w=1660;dt=.39
    elif f<108:n=3;w=1840;dt=.39
    elif f<163:n=5;w=1650;dt=.39
    elif f<182:n=3;w=1970;dt=.38
    else:
        dv=abs(motion.wing(f+.5)-motion.wing(f-.5)).max()
        n=min(7,2+int(dv*.56))
        w=2150 if n<4 else (1790 if n<7 else 1510)
        dt=.296
    return w,(np.arange(n)+.5-n*.5)*(dt/n),dt/n
class Render:
    def __init__(self):
        self.stage=motion.Stage()
        self.lens=optics.Lens(paint.make())
        self.garden=garden.Garden()
        self.spark=sparks.Dust(self.stage)
        self.grain=np.random.default_rng(8273).normal(size=(1200,1200)).astype('f')
    def camera(self,f,preview=False):
        w,samples,binwidth=shutter(f,preview)
        rgb=np.zeros((1200,1200,3),'f')
        alpha=np.zeros((1200,1200),'f')
        occlusion=None
        cam=motion.camera(f)
        delta=None
        if binwidth and f>=26 and f!=117:
            def xy(t):return motion.project(self.stage.geometry(t)[0][:,:3],motion.camera(t))
            delta=np.ascontiguousarray((xy(f+.18)-xy(f-.18))*(binwidth/.36*w/1200),'f')
        for i,off in enumerate(samples):
            hold=i==len(samples)//2
            v,t,pose=self.stage.geometry(f+off)
            visual,depth,mirror,shade=self.lens.view(v,t,motion.camera(f+off),w,hold,delta)
            reduced=smaller(visual,1200)
            if visual.shape[2]==4:
                alpha+=reduced[:,:,3]
                rgb+=reduced[:,:,:3]
            else:
                alpha+=smaller((depth>0).astype('f'),1200)
                rgb+=reduced
            if hold:
                occlusion=cv2.resize(depth,(1200,1200),interpolation=cv2.INTER_NEAREST)
                plate=self.garden.plate(f,cam,pose,mirror)
        alpha/=len(samples);rgb/=len(samples)
        rgb/=np.maximum(1.,alpha[:,:,None])
        rgb+=plate*np.maximum(0.,1.-alpha[:,:,None])
        self.spark.apply(rgb,occlusion,f,cam)
        src=np.maximum(smaller(rgb,600)-167,0)
        near=cv2.GaussianBlur(src,(0,0),2.27)
        far=cv2.GaussianBlur(smaller(src,150),(0,0),3.6)
        near=cv2.resize(near,(1200,1200),interpolation=cv2.INTER_LINEAR)
        far=cv2.resize(far,(1200,1200),interpolation=cv2.INTER_LINEAR)
        return film(rgb,near,far,self.grain,f)
def init():
    global renderer
    renderer=Render()
def image(f):
    return renderer.camera(f,False)
def queue(pool):
    issued=0
    q=deque()
    for i in range(300):
        while issued<300 and len(q)<5:
            q.append(pool.submit(image,issued));issued+=1
        yield q.popleft().result()
def render_movie(workers):
    Path('keyframes').mkdir(exist_ok=True)
    cmd=['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pixel_format','bgr24','-video_size','1200x1200',
         '-framerate','30','-i','pipe:0','-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
         '-c:v','libx264','-preset','slow','-crf','14','-pix_fmt','yuv420p','-threads','2',
         '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart','cache/work.mp4']
    t=time.time()
    process=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        with ProcessPoolExecutor(max_workers=workers,initializer=init) as pool:
            for f,frame in enumerate(queue(pool)):
                process.stdin.write(frame.tobytes())
                if f in KEYS:cv2.imwrite(f'keyframes/{f:03}.png',frame)
                if f%10==0 or f==299:
                    print(f'{f+1:3}/300   {time.time()-t:.1f}s',flush=True)
    finally:
        process.stdin.close()
        code=process.wait()
    if code:raise RuntimeError(f'encoder exited {code}')
    Path('cache/work.mp4').replace('film.mp4')
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--movie',action='store_true')
    parser.add_argument('--preview',nargs='+',type=int,default=[])
    parser.add_argument('--quality',action='store_true')
    parser.add_argument('--workers',default=2,type=int)
    opts=parser.parse_args()
    if opts.preview:
        render=Render()
        for f in opts.preview:
            t=time.time()
            img=render.camera(f,not opts.quality)
            cv2.imwrite(f'cache/test{f}.png',img)
            print(f,'%.2fs'%(time.time()-t),flush=True)
    if opts.movie:
        # also build textures and paired shell meshes before workers start
        paint.make()
        motion.ceramic.mesh()
        render_movie(opts.workers)
if __name__=='__main__':main()
