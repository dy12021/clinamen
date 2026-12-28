"""Tools shared by the procedural plate, the mesh and the spray. Working space is RGB."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
import math
import numpy as np
import cv2
from numba import njit
from scipy.interpolate import PchipInterpolator
from functools import lru_cache
cv2.setNumThreads(1)
pi=np.pi
tau=2*pi

def ss(a,b,x):
    u=np.clip((x-a)/(b-a),0.,1.)
    return u*u*(3.-2.*u)
def sat(a):
    return np.clip(a,0.,1.)
def curve(x,*pts):
    a,b=zip(*pts)
    return PchipInterpolator(a,b)(np.clip(x,a[0],a[-1]))
def blend(a,b,u):
    a=np.asarray(a,np.float32); b=np.asarray(b,np.float32)
    return a+(b-a)*np.asarray(u,np.float32)[...,None]
def vec(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def unit(a):
    return a/np.sqrt((a*a).sum(-1,keepdims=True)+1e-16)
def rng(seed):
    return np.random.default_rng(seed)
def fb(shape,xs,ys,r=1,octaves=6,gain=.56):
    h,w=shape
    if type(r)==int: r=rng(r)
    im=np.zeros(shape,np.float32)
    k=1.
    for _ in range(octaves):
        a=r.standard_normal((max(2,int(ys+.5)),max(2,int(xs+.5))),dtype=np.float32)
        im+=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC)*k
        k*=gain
        xs*=2.02;ys*=2.02
        if xs>2*w or ys>2*h:break
    return im
def grid(w,h=None):
    if h is None:h=w
    return np.arange(w,dtype='f4')[None,:],np.arange(h,dtype='f4')[:,None]
def save(path,frame):
    cv2.imwrite(str(path),np.clip(frame,0,255).astype(np.uint8)[...,::-1])
def horizon(t):
    return 660+148*ss(.6,3.6,t)-93*ss(3.72,5.68,t)+143*ss(5.8,9.85,t)
def tide(t):
    return horizon(t)+141
def pan(t):
    return -45*ss(.6,5.3,t)+28*ss(5.4,9.8,t)
def opacity_over(canvas,pic,alpha):
    canvas+=(pic-canvas)*alpha[...,None]
def glow(im,rad):
    h,w=im.shape[:2]
    s=max(1,round(rad*.48))
    a=cv2.resize(im,(max(1,w//s),max(1,h//s)),interpolation=cv2.INTER_AREA) if s>1 else im
    a=cv2.GaussianBlur(a,(0,0),rad/s)
    return cv2.resize(a,(w,h),interpolation=cv2.INTER_LINEAR) if s>1 else a
