"""
Slope after the shower. Independent procedural illustration and animation.
World coordinates in metres along / across the sloping track. No input assets.
"""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'
import math, random, sys, time, subprocess, argparse
from math import sin,cos,pi,tau,exp,sqrt,floor,hypot,atan2
from random import Random
from functools import lru_cache
from contextlib import contextmanager
import cv2, skia as sk, numpy as np
cv2.setNumThreads(2)
cv2.ocl.setUseOpenCL(False)
START=time.time()
def report(*s):
    print('%.1fs'%(time.time()-START),*s,flush=True)
SIZE=1200
S=1.0
linear=sk.SamplingOptions(sk.FilterMode.kLinear)
c=None
def clamp(a): return max(0.,min(1.,a))
def lerp(a,b,w): return a+(b-a)*w
def smooth(a,b,t):
    z=clamp((t-a)/(b-a))
    return z*z*(3-2*z)
def pulse(t,at,d): return exp(-((t-at)/d)**2)
@lru_cache(None)
def rgb(a):
    k=int(a,16)
    return ((k>>16)&255,(k>>8)&255,k&255)
def mix(a,b,u):
    A=rgb(a) if type(a)==str else a
    B=rgb(b) if type(b)==str else b
    u=clamp(u)
    return tuple(round(x+(y-x)*u) for x,y in zip(A,B))
def value(a,alpha=1):
    if type(a)==str: a=rgb(a)
    if len(a)==4: alpha*=a[3]
    return sk.ColorSetARGB(round(clamp(alpha)*255),*a[:3])
def rgba(a,k):
    return (*(rgb(a) if type(a)==str else a)[:3],k)
def grad(x1,y1,x2,y2,*cols,pos=None):
    return sk.GradientShader.MakeLinear([(x1,y1),(x2,y2)],list(map(value,cols)),pos)
def radial(x,y,r,*cols,pos=None):
    return sk.GradientShader.MakeRadial((x,y),r,list(map(value,cols)),pos)
def pen(col,a=1.,w=0,sm=0,mode=None):
    p=sk.Paint(AntiAlias=True)
    if type(col) in (tuple,str,list):
        p.setColor(value(col,a))
    else:
        if col is not None:p.setShader(col)
        p.setAlphaf(clamp(a))
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
        p.setStrokeWidth(w)
    if sm:p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle,sm))
    if mode is not None:p.setBlendMode(mode)
    return p
def box(x,y,w,h,col,a=1,r=0,border=0):
    p=pen(col,a,border)
    rect=sk.Rect.MakeXYWH(x,y,w,h)
    if r:c.drawRoundRect(rect,r,r,p)
    else:c.drawRect(rect,p)
def ell(x,y,rx,ry,col,a=1,w=0,sm=0):
    c.drawOval(sk.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry),pen(col,a,w,sm))
def dot(x,y,r,col,a=1,w=0,sm=0):
    c.drawCircle(x,y,r,pen(col,a,w,sm))
def line(x,y,X,Y,col,w=1,a=1,sm=0):
    c.drawLine(x,y,X,Y,pen(col,a,w,sm))
def path(p):
    if isinstance(p,sk.Path):return p
    q=sk.Path()
    q.moveTo(*p[0])
    for e in p[1:]:
        if len(e)==2:q.lineTo(*e)
        elif len(e)==4:q.quadTo(*e)
        else:q.cubicTo(*e)
    return q
def poly(pts,col,a=1,w=0,sm=0):
    c.drawPath(path(pts).close(),pen(col,a,w,sm))
def stroke(pts,col,w=1,a=1,sm=0):
    c.drawPath(path(pts),pen(col,a,w,sm))
def halo(x,y,r,col,a=1,k=1):
    with tr(x,y,sx=1,sy=k):
        dot(0,0,r,radial(0,0,r,rgba(col,a),rgba(col,.35*a),rgba(col,.08*a),rgba(col,0),pos=[0,.31,.67,1.]))
def shine(x,y,r,k=1,a=1,col="fffdec",twist=.14):
    halo(x,y,2.3*r,col,a*.35,k)
    with tr(x,y,rot=twist,sx=r,sy=k*r):
        poly([(0,-1),(.045,-.105,.66,0),(.045,.08,0,1),(-.045,.08,-.66,0),(-.045,-.105,0,-1)],col,a)
    dot(x,y,max(.4,r*.13),col,a)
@contextmanager
def tr(x=0,y=0,rot=0,sx=1,sy=None):
    c.save(); c.translate(x,y)
    if rot:c.rotate(math.degrees(rot))
    if sy is None:sy=sx
    if sx!=1 or sy!=1:c.scale(sx,sy)
    try:yield
    finally:c.restore()
@contextmanager
def clip(p):
    c.save(); c.clipPath(path(p).close(),True)
    try:yield
    finally:c.restore()
def surface(w,h,m=None):
    if m is None:m=S
    s=sk.Surface(round(w*m),round(h*m))
    return s
@contextmanager
def painton(surf,m=None,x=0,y=0):
    global c
    old=c;c=surf.getCanvas(); c.save()
    if m is None:m=S
    c.scale(m,m);c.translate(x,y)
    try:yield
    finally:c.restore();c=old
def img(image,x=0,y=0,w=None,h=None,a=1,sm=0,mode=None):
    if w is None:w=image.width()/S
    if h is None:h=image.height()/S
    if sm:p=pen(None,a,mode=mode);p.setImageFilter(sk.ImageFilters.Blur(sm,sm))
    else:p=pen(None,a,mode=mode) if a!=1 or mode else None
    if image.uniqueID() in large_maps:
        # Crop before resampling. Premultiplication keeps the wet leaf edges intact.
        raw=large_maps[image.uniqueID()]
        A=np.array(c.getTotalMatrix().get9()).reshape(3,3)
        A=A@np.array([[w/image.width(),0,x],[0,h/image.height(),y],[0,0,1.]])
        x0,y0,x1,y1=c.getDeviceClipBounds()
        d=A@np.array([[0,image.width(),image.width(),0],[0,0,image.height(),image.height()],[1,1,1,1]])
        x0=max(x0,int(np.floor(d[0].min()))-1)
        y0=max(y0,int(np.floor(d[1].min()))-1)
        x1=min(x1,round(d[0].max())+1);y1=min(y1,round(d[1].max())+1)
        if x1<=x0 or y1<=y0:return
        A[0,2]-=x0;A[1,2]-=y0
        mat=cv2.warpAffine(raw,A[:2],(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)
        c.save();c.resetMatrix()
        c.drawImage(asimg(mat),x0,y0,sk.SamplingOptions(),p)
        c.restore()
    else:c.drawImageRect(image,sk.Rect.MakeXYWH(x,y,w,h),linear,p)
large_maps={}
def asimg(arr,opaque=False):
    return sk.Image.fromarray(np.ascontiguousarray(arr),colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kOpaque_AlphaType if opaque else sk.AlphaType.kPremul_AlphaType)
def bgra(im):
    return im.toarray(colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
def blur(im,r,ry=None):
    if not r:return im
    return asimg(cv2.GaussianBlur(bgra(im),(0,0),r,sigmaY=r if ry is None else ry))
def quad(image,pts,a=1):
    m=sk.Matrix()
    if not m.setPolyToPoly([(0,0),(image.width(),0),(image.width(),image.height()),(0,image.height())],pts):return
    c.save();c.concat(m)
    c.drawImage(image,0,0,linear,pen(None,a) if a!=1 else None)
    c.restore()

def field(h,w,bands,seed):
    rng=np.random.default_rng(seed)
    n=np.zeros((h,w),np.float32)
    for dx,dy,strength in bands:
        sm=rng.standard_normal((max(2,round(h/dy)),max(2,round(w/dx))),dtype=np.float32)
        n+=cv2.resize(sm,(w,h),interpolation=cv2.INTER_CUBIC)*strength
    return n
def warp(im,strength,seed):
    arr=bgra(im)
    h,w=arr.shape[:2]
    b=[(48,41,.82),(16,15,.43),(5,6,.16),(2,2,.07)]
    x=field(h,w,b,seed)*strength+np.arange(w,dtype=np.float32)
    y=field(h,w,b,seed+1)*strength+np.arange(h,dtype=np.float32)[:,None]
    return asimg(cv2.remap(arr,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
# Turquoise bay and terraced headlands
SUN=(356,200)
HORIZON=356
def make_sky():
    s=surface(1480,835)
    with painton(s,x=130,y=80):
        box(-150,-90,1600,520,grad(175,-40,222,408,'469ec8','88d6e8','d7f3ed','ffeabf',pos=[0,.4,.82,1]))
        halo(*SUN,553,'ffefbd',.68)
        halo(*SUN,301,'fff6d3',.82)
        halo(*SUN,120,'fffefa',.98)
        dot(*SUN,26,'fffef6',.8)
        # Sea reflected light
        box(-150,356,1580,437,grad(180,356,170,700,'89ccce','6ec6d0','47adbe','438399','5d99a4'))
        halo(350,415,355,'fff7c6',.82,.43)
        halo(322,385,176,'fffbd8',.81,.54)
        R=Random(415)
        for i in range(2600):
            x=R.uniform(-120,1300)
            y=356+260*R.random()**1.5
            d=(y-350)/220
            length=R.uniform(3,43)*(.45+d)
            warm=pulse(x,330,(y-321)*1.03+79)
            col=mix(R.choice(['428ba6','307a93','cef0e2','fffdee']),R.choice(['fff8d2','fffbe1','ccbb8c']),warm)
            ell(x,y,length,.33+1.2*d,col,R.uniform(.06,.37))
        for i in range(540):
            y=357+170*R.random()**1.65
            x=R.gauss(346-(y-350)*.28,19+(y-300)*.48)
            ell(x,y,R.uniform(1,15),R.uniform(.25,1.6),'fffdeb',R.uniform(.25,.98))
        for x,y,w,h in [(88,381,35,2.8),(224,410,64,5.3)]:
            sail(x,y,w,h)
        # layers are built in atmospheric perspective
        coast(76,[(-144,296),(13,295),(77,321),(129,319),(212,349),(271,355)],357,'9fcaca','bad7c9',4)
        coast(21,[(358,357),(445,341),(502,334),(576,298),(619,296),(684,255),(744,271),(821,251),(914,200),(1121,229),(1310,282)],357,'85b8c6','a1caca',7)
        coast(34,[(478,368),(549,348),(611,344),(712,303),(806,299),(920,245),(1056,205),(1230,262),(1350,200)],368,'659ead','8fbfbf',8)
        coast(17,[(-130,266),(-5,316),(69,330),(91,348),(143,361),(164,365)],366,'6ea9b2','8abcba',5)
        coast(47,[(533,391),(601,364),(670,358),(753,339),(847,298),(910,284),(1059,230),(1130,191),(1360,198)],392,'4c8994','77aaa6',8)
        for j in range(330):
            x=R.uniform(543,1120)
            y=R.uniform(380-(x-542)*.174,394)
            w=R.uniform(2,10)
            h=R.uniform(3,11)
            col=R.choice(['b7d2c1','91b7b1','6099a4','d5dbbf','abc8bb'])
            box(x,y-h,w,h,col,.9)
            box(x+w*.5,y-h,w*.5,h,'407f97',.4)
            box(x-1,y-h-1,w+2,1.4,'508797',.8)
        coast(138,[(490,428),(559,395),(675,380),(697,364),(756,363),(836,336),(952,303),(1050,260),(1150,211),(1350,192)],443,'377c82','6aa49a',6,True)
        coast(222,[(-130,361),(-14,385),(33,411),(63,417),(89,444),(145,450)],453,'467f8a','73aba0',3,True)
        halo(349,353,254,'fff3c3',.46,.42)
    return s.makeImageSnapshot()
def coast(seed,pts,base,top,bot,d,trees=False):
    r=Random(seed);ridge=[]
    for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
        for x in range(x1,x2,2):
            y=lerp(y1,y2,(x-x1)/(x2-x1))+d*(.46*sin(x*.084+seed)+.24*cos(x*.19)+.16*sin(x*.37)+r.uniform(-.21,.23))
            ridge.append((x,y))
    p=ridge+[(x2,base),(pts[0][0],base)]
    poly(p,grad(x1,base-110,x1,base,top,bot))
    with clip(p):
        for j,(x,y) in enumerate(ridge):
            if j%4:continue
            poly([(x-26,y),(x+19,y-8),(x-85,base+22),(x-45,y+14)],r.choice([bot,top,'ffe7b6']),r.uniform(.004,.043))
    if trees:
        for x,y in ridge:
            dot(x,y+r.uniform(-1,4),r.uniform(1,4),mix(top,bot,r.uniform(0,.9)))
            if r.random()<.18:ell(x,y-2,1.5,r.uniform(3,10),mix(top,bot,r.random()))
def sail(x,y,w,h):
    ell(x-w*.56,y+.8,w*.8,h*.25,'fff9df',.9)
    poly([(x-w*.33,y-h*.66),(x+w*.28,y-h*.72),(x+w*.19,y),(x-w*.22,y)],'417f8d',.65)
    poly([(x,y-h*4.9),(x-w*.21,y-h*1.15),(x,y-h)],'fffde9')
    poly([(x+h*.32,y-h*4.2),(x+w*.17,y-h*1.2),(x+h*.19,y-h)],'fffae4')
def make_clouds():
    s=surface(1520,511)
    r=Random(913)
    with painton(s,x=150,y=80):
        # Flat, wind-combed wisps
        for i in range(24):
            x=r.uniform(-40,1040); y=r.uniform(-65,236)
            stretch=r.uniform(82,306)
            poly([(x,y),(x+stretch*.8,y-17,x+stretch,y-25),(x+stretch*.52,y-10,x+stretch*.39,y-4),(x,y+4)],'fffef3',r.random()*.38)
        # banks of cumulus
        for x,y,w,h in [(-26,202,297,103),(33,253,242,108),(713,239,297,78),(1005,181,394,202),(887,202,185,130),(1157,131,224,248),(1213,237,390,99),(123,302,294,63),(534,277,164,48)]:
            sunward=1 if x<380 else -1
            for j in range(29):
                u=r.uniform(-1,1)
                f=sqrt(1-u**2)
                rx=r.uniform(.09,.36)*w*f+16
                ry=r.uniform(.17,.50)*h*f+3
                X=x+u*w;Y=y-r.uniform(.24,.58)*f*h+ry*.2
                col=mix('b2dbe0','fffdf0',.6+.15*r.random())
                gradc=grad(X,Y-ry,X,Y+ry,'fffdf2',col,'b2dbe0','c4e7df')
                ell(X,Y,rx,ry,gradc,.93)
                for i in range(5):
                    v=r.uniform(-1,1)
                    a=X+v*rx
                    b=Y-ry*sqrt(1-v*v)
                    ell(a,b,rx*.27,ry*.2,grad(a,b-ry*.2,a,b+ry*.2,'fffdf2',rgba('fff8de',0)),.7)
            ell(x,y,w*1.25,h*.27,grad(x,y-h*.27,x,y+h*.27,rgba('edf3e4',0),rgba('e2f5e8',.77),rgba('fffcdf',.23)))
        for i in range(4):halo(380+60*i,222+23*i,113,'fffde6',.41,.76)
    return warp(s.makeImageSnapshot(),5.8*S,159)
def glints(t):
    r=Random(123)
    for i in range(103):
        y=r.uniform(359,548)
        x=r.gauss(338,.4*(y-310)+37)
        a=.5+.49*sin(t*r.uniform(2.5,6.8)+i)
        g=r.uniform(2,5.2)
        if a>.75:shine(x,y,(.3+(y-355)/130)*g,a=(a-.75)*3.5,col="fffef2")
        ell(x,y,9*a,.92,'fffeef',a*.88)
    with tr(393+t*5.1,445+.8*sin(t*2.7),rot=.018*sin(t*1.42)):
        sail(0,0,99,9)
def gull(t,x,y,size,phase):
    flap=sin(t*5.7+phase)*(.25+.75*smooth(.03,.6,sin(t*1.43+phase)))
    with tr(x,y+.93*sin(t*3+phase),rot=-.13+.1*sin(t+phase),sx=size):
        for side in [-1,1]:
            with tr(0,0,-.2,sx=side,sy=1):
                b=flap*4-1
                p=[(-2,1),(4,b-4,8,b-3),(12,b-3,17,b+flap*2),(8,b-4,3,b+4,0,3)]
                poly(p,'467d91',.78)
                stroke([(-2,1),(4,b-4,8,b-3),(12,b-3,17,b+flap*2)],'fff9da',.95,.94)
        ell(0,1,3,1.3,'fff7d4')


# Perspective. z measures optical depth on the track centreline. u points to the near verge.
F=1750; VP=1860; VY=252
CT=F/hypot(F,VP-600)
ST=sqrt(1-CT*CT)
SHIFT=0
def project(z,u=0,h=0):
    d=z-ST*u
    return (VP-(26000-SHIFT-F/CT*u)/d,VY+(9500-F*h+103*u)/d)
def baseY(x,u=0):
    return VY+(9500+103*u)*(VP-x)/(26000-SHIFT-F/CT*u)
def ground_quad(u,v,h=0,z0=9,z1=59,other=None):
    if other is None:other=h
    return [project(z0,u,h),project(z1,u,h),project(z1,v,other),project(z0,v,other)]
def railway_line(u,h,col,w,a=1,z0=8,z1=68):
    poly(ground_quad(u-w*.5,u+w*.5,h,z0,z1),col,a)
def wrdepth(x,u=0):
    return (26000-SHIFT-F/CT*u)/(VP-x)+ST*u
def grass(x,y,w,h,r,cols):
    for i in range(int(.58*w)):
        X=x+r.uniform(-.5,.5)*w; b=r.uniform(.38,h)
        d=r.uniform(-.5,.5)*b
        poly([(X-1,y),(X+d*.18,y-b*.65,X+d,y-b),(X+1,y)],r.choice(cols))
def cluster(x,y,rad,colors,r):
    dark,mid,lit,bright=colors
    ell(x,y,rad,rad*.82,grad(x-rad*.4,y-.88*rad,x+rad*.41,y+.65*rad,lit,mid,dark))
    for i in range(int(52+1.17*rad)):
        angle=r.uniform(0,tau)
        w=r.random()**.43
        u=cos(angle)*w;v=sin(angle)*w
        k=clamp(.44-u*.24-v*.42+r.uniform(-.17,.16))
        col=mix(dark,mid,k*2) if k<.5 else mix(mid,lit,(k-.5)*2)
        px=x+rad*u;py=y+rad*.82*v
        R=r.uniform(.04,.24)*rad
        ell(px,py,R,R*r.uniform(.54,1.35),col)
        for j in range(4):
            a=r.uniform(0,tau)
            q=r.uniform(.1,.4)*R
            ell(px+cos(a)*R,py+sin(a)*R,q,q*1.35,mix(col,r.choice(colors[:3]),.18))
        if k>.68:
            for j in range(6):
                lx=px+r.uniform(-1,1)*R;ly=py-r.uniform(.2,1.05)*R;q=rad*r.uniform(.012,.057)
                poly([(lx-q,ly),(lx+q*.6,ly-1.7*q),(lx+q,ly-.3*q),(lx-q*.73,ly+q*.45)],mix(lit,bright,r.uniform(.1,1)))
TREE=['164c59','347567','649858','c7d869']
FAR=['35737c','519188','84af79','c6d890']
CEDAR=['1a4d59','2c7370','59966b','b4d87b']
def pine(x,y,h,r,fog=False):
    pal=FAR if fog else CEDAR
    line(x,y-h*.91,x,y,pal[0],h*.03)
    for i in range(43):
        k=(i+.3)/43
        X=x+h*(.009-k*.019)
        Y=y-h+h*k*.84
        q=h*(k**.7)*r.uniform(.09,.17)+.011*h
        p=[(X,Y-h*.03),(X+q,Y+q*.72),(X+q*.21,Y+q*.42),(X+q*.31,Y+q*.68),(X-q,Y+q*.37)]
        poly(p,mix(pal[0],pal[1],r.random()))
        poly([p[0],p[-1],(X-q*.33,Y+q*.15)],mix(pal[2],pal[3],r.uniform(0,.42)))
def cottage(X,Y,w,seed,d=0):
    R=Random(seed)
    base=R.choice(['f5dfa5','f6e8bf','fff5d3','e9daab','eddaaa'])
    shade=R.choice(['9eb4a9','cbba96','8daba4','91a5a3'])
    shadow='497584'
    tile=R.choice(['2d6074','33657a','456f7d','6a898a','356376','627e82','b86554','7a8782'])
    roofcol=mix(tile,'d7d7ab',.31)
    hip=R.uniform(20,41)
    facade=R.uniform(31,55)
    yroof=R.uniform(-6,13)
    wall=R.uniform(37,76)
    with tr(X,Y,sx=w/120):
        # lower walls, siding, rain shadows
        poly([(0,0),(facade,-hip),(facade+31,0),(facade+31,wall),(0,wall+3)],base)
        poly([(facade+31,0),(126,yroof),(126,wall-2),(facade+31,wall)],shade)
        poly([(0,0),(facade,-hip),(facade+31,0),(facade+31,10),(facade,-hip+9),(0,11)],shade)
        for y in range(16,round(wall),5):
            line(0,y,facade+31,y-1,shade,.53)
        for ix in range(2):
            x=7+ix*31; y=15
            box(x-1,y-1,23,22,'875849')
            box(x,y,21,19,grad(x,y,x+3,y+19,'26586a','6e9390','9ec3b2'))
            box(x,y,5,19,base,R.uniform(.41,.9))
            box(x+17,y,4,19,base,.57)
            line(x+10,y,x+10,y+20,shadow,.9)
            box(x-3,y+20,26,2,'684e40')
            box(x-3,y+19,26,1,'fffae1')
            box(x-2,y-3,25,2,shadow)
        for ix in range(2):
            x=facade+35+ix*20;y=13+ix*.12*yroof
            box(x,y,16,19,shadow)
            box(x+2,y+1,5,17,'adc5af',.58)
            box(x+8,y+2,8,14,'2b5571')
        if seed%3:
            box(2,31,62,12,shadow,.47)
            for x in range(2,66,5):
                line(x,29,x,43,shadow,1.5)
            box(1,29,65,1.3,shadow)
            box(1,27.9,65,.95,'ffe8bc')
            box(1,41,66,3,'684e40')
            if seed%4:
                for i in range(9):
                    dot(R.uniform(3,29),R.uniform(35,39),R.uniform(.8,3.3),R.choice(['68915b','a8b44e','cf704b']))
        # Timbers and tiled roof
        poly([(facade+29,3),(138,yroof+3),(123,yroof+10),(facade+31,13)],shadow)
        poly([(facade,-hip),(97,yroof-hip),(138,yroof+3),(facade+32,3)],grad(facade,-hip,facade+33,4,roofcol,tile,tile))
        for i in range(16):
            f=i/16
            x=lerp(facade,97,f)
            line(x,lerp(-hip,yroof-hip,f),lerp(facade+32,138,f),lerp(3,yroof+3,f),R.choice([tile,roofcol,shadow]),1.9)
        for i in range(7):
            f=i/7
            line(lerp(facade,facade+32,f),lerp(-hip,3,f),lerp(97,138,f),lerp(yroof-hip,yroof+3,f),mix(tile,'192f51',.4),1.3,.81)
        for q in [[(-7,5),(facade,-hip),(facade+33,3),(139,yroof+3)],[(facade-2,-hip-1),(100,yroof-hip-1)]]:
            stroke(q,mix(tile,'1a4461',.44),4.3)
            stroke([(x,y-2.2) for x,y in q],mix('ffefbd',roofcol,.44),1.5)
        for i in range(3):
            box(facade-10,-hip*.58+i*2.4,12,1.2,shadow)
        if seed%5==0:
            line(facade,-hip-3,facade,-hip-43,shadow,1)
            for i in range(3):
                line(facade-15*i*.53,-hip-40+i*5,facade+15*i*.53,-hip-41+i*5,shadow,.75)
        box(facade+30,6,1.6,wall-4,shadow)
        if d:box(-13,-53,175,wall+66,'88c7ca',d)
def village():
    s=surface(1630,730)
    R=Random(669)
    with painton(s,x=210,y=0):
        # Distant rooflines and evergreen trees
        for j in range(22):
            x=650+j*39+R.uniform(-17,17)
            y=665-x*.38+R.uniform(-7,40)
            cluster(x,y+19,R.uniform(22,64),FAR,R)
            if j%3==1:pine(x-18,y,R.uniform(45,101),R,True)
            cottage(x,y,R.uniform(43,100),115+j)
        for i in range(116):
            x=R.uniform(556,1500);y=R.uniform(724-x*.37,792-x*.32)
            cluster(x,y,R.uniform(14,38),R.choice([FAR,TREE,CEDAR]),R)
        for x,y,w,seed in [(474,512,84,132),(542,506,127,80),(686,443,66,110),(766,411,115,150),(918,370,137,111),(1053,358,187,13),(1260,281,192,17)]:
            cottage(x,y,w,seed)
        for i in range(26):
            x=R.uniform(-194,542);y=R.uniform(548-x*.1,605)
            cluster(x,y,R.uniform(19,59),FAR,R)
        for x,y,w,seed in [(-150,484,123,187),(-12,492,126,63),(125,526,113,164),(195,512,61,99),(289,535,113,135),(375,514,113,164),(461,560,120,63)]:
            cottage(x,y,w,seed)
        for i in range(143):
            x=R.uniform(-208,1464);y=R.uniform(589-x*.12,745-x*.23)
            cluster(x,y,R.uniform(13,48),R.choice([TREE,CEDAR]),R)
        for x,y,h in [(623,505,92),(695,481,135),(718,465,91),(843,472,133),(870,442,140),(886,424,87),(1199,421,203),(1246,408,182),(243,551,78),(258,555,106),(268,573,76),(18,571,94)]:
            pine(x,y,h,R)
        for x,y,w,seed in [(-76,611,148,16),(102,618,150,5),(266,607,163,26),(619,509,139,10),(821,486,149,78),(980,423,205,17),(1162,405,217,158)]:
            cottage(x,y,w,seed)
        halo(270,480,438,'ffe4ac',.35,.58)
    return warp(s.makeImageSnapshot(),1.13*S,5541)


# Enamel and timber tram. Artwork in centimetres, top origin at the 3.75 m roof.
L=10.86; W=2.54; H=3.75; C=.142
PALE='ffefc3'; CREAM='ffdc9c'; SHADOW='243747'; RUBBER='202f3b'; BRASS='e4ac62'
def brass(x,y,w,h,shade=False):
    box(x,y,w,h,grad(x,y,x,y+h,*(['d59641','ffe8a0','ac623b'] if shade else ['fff5bc','ffd17d','ac633a'])))
def metal(x,y,w,h,r=0):
    box(x,y,w,h,grad(x,y,x,y+h,'e4dabb','63848d','416172','274251','8aa3a2'),r=r)
def rivet(x,y,r):
    dot(x,y+.36*r,r,'172f41')
    dot(x,y,r,'71959c')
    dot(x-.17*r,y-.31*r,r*.47,'e9e9cc')
def lens(x,y,r,on=1,color='fff391'):
    dot(x,y+2,r+2.5,'6b3333')
    dot(x,y,r+1.9,grad(x-r,y-r,x+r,y+r,'ffefb5','b8814d','514150','e7d68d'))
    dot(x,y,r,SHADOW)
    dot(x,y,.85*r,radial(x-2,y-3,r,'fffcd6',color,'fd9c39' if on else '9f3634'))
    dot(x-r*.27,y-r*.33,r*.25,'fffbe0')
    if on:
        dot(x,y,r*.63,'fffddc',.97)
        halo(x,y,r*2.6,'ffbd39',.57)
def emblem(x,y,size):
    with tr(x,y,sx=size):
        dot(0,0,17,'803b34')
        dot(0,0,16,'ffeba3')
        dot(0,0,13.6,'36677b')
        dot(-.3,-1,8,'feaf50')
        for i in [3,7]:
            for j in range(2):
                stroke([(-10,i),(-4,i-4,2,i),(5,i+2,10,i-1)],['36677b','fff2ab'][j],[4,1.8][j])
        dot(-7.7,-8.7,1.6,'fffde5')
def person(x,y,k,face,seed,driver=False):
    R=Random(seed)
    skin=R.choice(['d19774','daaa81','efbf8e'])
    hair=R.choice(['122739','292736','1c2e40'])
    coat=R.choice(['4a797f','edb266','ac5552','9bbeb2','6d5e50']) if not driver else '9ab6ad'
    with tr(x,y,sx=k*face,sy=k):
        if seed%3==0 and not driver:
            ell(-2,2,10.4,16.5,hair)
            ell(-11,11,5,9,hair)
        box(-4,5,8,12,skin)
        poly([(-6,11),(-21,14,-22,20),(-25,50),(18,50),(16,19),(13,14,7,12)],coat)
        ell(0,0,9,12,skin)
        poly([(6,-3),(11.4,2),(8,3),(7,8),(1,11),(-5,8)],skin)
        if not driver:
            poly([(-12,0),(-11,-18,7,-13,10,-6),(8,0,5,-3),(2,-2,0,5),(-4,11,-9,10)],hair)
        else:
            poly([(-9,-9),(5,-10),(4,-6,1,-6),(-1,3),(-3,7,-8,8),(-11,5)],hair)
            poly([(-10,-5),(-14,-10),(-16,-16,12,-16,12,-12),(8,-6)],'11304b')
            line(-10,-5,8,-6,'d59847',2)
            poly([(-5,-5),(14,-7),(13,-3,4,-3)],hair)
            dot(6,-10,1.5,'ddb569')
            poly([(-6,10),(3,16),(0,20),(-10,13)],'ebd9b3')
            poly([(3,16),(5,21),(1,33),(5,37),(8,19)],'1e3348')
        ell(-2,2,1.8,2.5,skin)
        ell(6.7,-.5,.9,1.4,hair)
        if face==-1:line(7,4,9,4,'956858',.9)
        poly([(-14,18),(-8,14,-4,23),(-1,30),(12,34),(12,40),(-8,38),(-16,28)],mix(coat,'192f40',.43))
def glass(x,y,w,h,seed,front=False,occ=0):
    R=Random(seed)
    box(x-3,y-4,w+6,h+8,'aa7245',r=7)
    box(x-3,y-2,w+6,h+8,'fff3be',r=7)
    box(x-2,y-2,w+4,h+4,'263241',r=6)
    rim=sk.Path.RRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x,y,w,h),4.5,4.5))
    with clip(rim):
        box(x,y,w,h,grad(x,y,x+38,y+h,*(['1c3447','476667','967555','4d5254'] if not front else ['385465','345465','1b3347','25404e'])))
        # Incandescent interior and the windows on the opposite side
        if not front:
            box(x-4,y+9,w+8,h*.26,grad(x,y,x,y+h*.34,'8b5b46','ffc06d','ffe494'))
            box(x+4,y+29,w-5,h*.64,grad(x,y+37,x+3,y+h,'617979','b6cbaa','96b3a5'))
            box(x+w*.62,y+28,4,h*.62,'725c51')
            box(x+16,y+23,w-4,4,'513735')
            box(x+3,y+8,w*.55,4,'fff7b7',r=2)
            halo(x+w*.38,y+10,w*.49,'ffc65d',.7)
            for ix in [x+15,x+w-16]:
                line(ix,y,ix-2,y+21,'463636',1.4)
                dot(ix-2,y+23,4.6,'fff0b7',.76,1.65)
            if occ:
                person(x+w*R.uniform(.27,.67),y+h*.63,R.uniform(.9,1.29),R.choice([1,-1]),seed)
            if occ>=2:
                person(x+w*.84,y+h*.76,.86,-1,seed+4)
            if seed%2:box(x-2,y,w+5,h,'104152',.17)
        else:
            poly([(x,y),(x+w,y+3),(x+w,y+h*.61),(x+w-8,y+h*.55),(x+14,y+h*.27),(x,y+h*.25)],'749b97',.56)
            box(x+6,y+11,w*.61,3.2,'ffcc7c',.8,r=1.6)
            box(x+w-11,y,6,h,'263646',.58)
            if occ:person(x+w*.49,y+h*.6,1.42,-1,554,True)
            box(x,y+h*.87,w,28,'20303a')
            box(x+w*.52,y+h*.8,w*.36,15,'263339',r=3)
        box(x,y,w,h,grad(x,y,x+36,y+h,rgba('137498',.54),rgba('4daad2',.22),rgba('10394b',.28)))
        poly([(x-13,y+49),(x+9,y+40,x+28,y+47),(x+58,y+42,x+115,y+8),(x+112,y),(x-16,y)],'cdeedf',.23)
        for xx,k in [(x+13,.21),(x+26,.13)]:
            poly([(xx,y),(xx+10,y),(xx-46,y+h),(xx-55,y+h)],'fffeda',k)
        box(x,y,w,h,'0b233d',.78,r=4.5,border=4)
        box(x,y,w,4,'b78d5c',.6)
        for i in range(28):
            q=R.uniform(x,x+w);v=R.uniform(y,y+h)
            ell(q,v,.63,R.uniform(.5,1.48),'d4eee1',R.uniform(.2,.53))
    if not front:
        metal(x-1,y+44,w+2,4)
        box(x,y+44,w,1,'f9d28a')
        rivet(x+4,y+46,.9)
    else:
        # two articulated wipers
        rivet(x+w*.5,y+3,1.95)
def enamel_front():
    s=surface(254,375,2.6)
    with painton(s,2.6):
        # underframe and buffer
        box(24,310,206,41,grad(0,303,4,352,'101a2b','1a2f41','394f61'),r=6)
        for i in range(4):
            metal(26,328+i*6,202,3,1)
        box(31,318,6,33,SHADOW);box(219,318,6,33,SHADOW)
        box(111,316,32,37,'1d2635',r=3)
        metal(114,337,26,9,2);rivet(127,341,4)
        # rolled roof and upper fascia
        box(0,20,254,304,grad(0,0,249,4,'922b2c','e84532','db3929','bc3031','7e2d37'),r=16)
        poly([(0,28),(6,9,56,5),(177,-3,239,8,254,28),(254,43),(0,43)],grad(0,1,0,43,'f7e5ba','b4b49a','73848a','31495d'))
        stroke([(5,24),(84,4,218,7,249,28)],'ffefbe',2,.88)
        metal(0,34,254,8,3)
        box(0,42,254,31,grad(0,42,0,76,'672736','c83227','ec5332'))
        brass(0,65,254,3)
        box(0,68,254,129,grad(0,75,3,195,'e9b166','ffe3a3','ffedbc','f2c27e'))
        for x in (20,127,234):
            box(x-3.5,75,7,110,'d6a164')
            box(x-3.5,75,2,110,'fff6ca')
        for x in (26,132):
            glass(x,78,96,105,x,True,x==26)
        # luminous enamel destination motif without lettering
        box(77,22,100,46,'683737',r=11)
        metal(78,19,98,46,9)
        box(83,23,88,38,'263647',r=7)
        box(85,25,84,34,grad(86,25,89,56,'fbd287','fff4b8','f7ca74'),r=5)
        dot(127,40,9,'e86636')
        poly([(91,53),(105,44),(112,46),(119,40),(137,51),(153,42),(165,53)],'3c7882')
        stroke([(91,52),(102,49,114,52),(127,56,135,52),(148,48,163,52)],'fff4ba',2)
        for side in (-1,1):
            with tr(127,0,sx=side,sy=1):
                for j in range(3):
                    line(61,49+j*3.7,87,49+j*3.7,'702b32',1.6)
                rivet(96,55,1.32)
                rivet(111,190,1.4)
                lens(90,165+44,6,0,'fa8238')
                # Pinstripes follow the central badge
                for off in (0,6):
                    stroke([(0,255+off),(22,249+off,58,240+off),(93,235+off,129,234+off)],'ec973f',3.4)
                    stroke([(0,254+off),(22,248+off,58,239+off),(93,234+off,129,233+off)],'ffdc8e',1.8)
                lens(85,257,15.8)
                box(72,285,26,5,'ffbc69',r=2)
                for j in range(4):
                    box(28,273+j*6,25,2.75,'6c2630',r=1.25)
                    line(28,275.6+j*6,53,275.6+j*6,'ef7b50',1.1)
                rivet(106,298,1.6)
                rivet(106,220,1.6)
                stroke([(104,212),(110,212,110,219),(110,278),(110,283,104,284)],'#ffd760'.strip('#'),2.1)
        brass(0,194,254,6)
        box(0,200,254,2,'93252e')
        emblem(127,251,1.17)
        brass(0,301,254,4)
        metal(1,308,252,14,4)
        line(12,313,242,313,'263747',2.1)
        for x in range(16,250,24):rivet(x,317,1.25)
        box(0,27,254,277,grad(0,98,254,98,rgba('6e2830',.45),rgba('fff091',.19),rgba('ffb85e',0),rgba('311f39',.34),pos=[0,.08,.2,1]))
        box(6,43,3,256,'ffc88b',.49)
    return s.makeImageSnapshot()
def enamel_side():
    s=surface(1086,375,1.85)
    with painton(s,1.85):
        box(18,303,1050,28,grad(0,303,0,332,'091c2e','2c4151'),r=4)
        box(332,316,231,32,'243648',r=4)
        metal(339,321,219,6,1)
        for x in range(357,550,11):
            line(x,330,x,342,'14283c',4.3)
        box(573,320,178,23,SHADOW,r=3)
        metal(575,325,174,5)
        box(12,22,1062,292,grad(4,25,4,315,'792532','bb3328','c9402c','cd4231','822a36'),r=6)
        # eaves
        box(7,21,1072,19,grad(0,21,0,40,'a39989','607689','2b4558'),r=8)
        metal(9,34,1068,8,2)
        box(12,43,1062,12,grad(0,43,0,55,'4c2532','8f2c32'))
        brass(12,65,1062,4,True)
        box(12,68,1062,129,grad(0,68,0,197,'be7b50','f4cb86','f6da99','ebb779'))
        brass(12,194,1062,6,True)
        box(12,200,1062,2,'762535')
        brass(12,233,1062,3,True)
        brass(12,239,1062,2,True)
        brass(12,301,1062,4,True)
        metal(12,308,1062,9,2)
        for i in range(7):
            x=229+i*91
            glass(x,78,78,105,534+i,False,[1,2,0,1,2,1,0][i])
            box(x-6,75,2,116,'ae6f48',.72)
            box(x-4,75,2,116,'fff2bb',.95)
            box(x-6,203,1,91,'893337',.62)
            box(x-4,203,1,90,'e45937')
            for y in (209,294):
                for xx in (x+2,x+75):
                    rivet(xx,y,1.18)
            if i==3:emblem(x+38,254,.89)
            if i in (0,6):
                for j in range(6):
                    box(x+9,251+6*j,61,4,'802834',r=2)
                    line(x+8,255+6*j,x+70,255+6*j,'de6a43',1)
        # two pairs of folding doors with brass kick plates
        for sign in [-1,1]:
            with tr(543,0,sx=sign,sy=1):
                glass(460,78,60,105,432,False,0)
                box(336,58,111,256,'3e2f3b',r=8)
                for x in (339,392):
                    box(x,62,51,246,grad(x,64,x,298,'b83631','e5502a','962435'),r=4)
                    box(x,68,51,129,'ebc98c')
                    glass(x+7,79,37,103,5,False,0)
                    box(x+8,214,35,68,'7b2831',r=3,border=2)
                    box(x+10,215,31,65,'d74b30',r=3,border=2)
                    for y in (196,201,289):brass(x,y,50,2)
                    metal(x+2,295,47,7)
                    for j in (3,47):
                        rivet(x+j,269,1.14)
                metal(336,308,111,8)
                box(344,316,94,12,SHADOW)
                metal(342,325,98,5)
                for x in [329,454]:
                    line(x,172,x,260,'672e2e',4.4)
                    line(x,172,x,260,'deb069',2.6)
                    line(x-.6,172,x-.6,260,'ffedb9',1.05)
                box(342,39,101,20,SHADOW,r=4)
                box(346,42,93,14,'ffc15c',r=2)
                for j in range(4):line(356+9*j,49,425-9*j,49,'ffdf82',5,.32)
                halo(394,50,62,'ffb94f',.4,.45)
                for j in range(3):box(464,50+j*4,47,2.1,'602c35')
                for j in range(7):box(468,251+j*5,44,3,'672333')
                box(531,34,1.4,264,'ff9e54',.74)
                box(527,34,2.1,264,'782535',.63)
        box(12,41,1062,269,grad(0,281,0,312,rgba('203254',.11),rgba('222342',.42)))
    return s.makeImageSnapshot()


def bogie(z,side):
    def point(u,h,v=0):return project(z+u*CT,side+v,h)
    for j in (-.83,.83):
        for r,col in [(.374,'0c1a2b'),(.34,'4e6671'),(.301,'182733'),(.23,'304259'),(.17,'162535'),(.107,'657176'),(.074,'33465b')]:
            poly([point(j+r*cos(a*tau/28),.38+r*sin(a*tau/28),.06) for a in range(28)],col)
    poly([point(-1.16,.61,.11),point(1.16,.61,.11),point(1.07,.246,.11),point(-1.07,.246,.11)],'1b2637')
    for h,col in [(.27,'48606b'),(.3,'14263a'),(.48,'425967')]:
        stroke([point(-1,h,.11),point(1,h,.11)],col,36/z)
    for j in (-.83,.83):
        dot(*point(j,.366,.13),202/z,'2d4050')
        dot(*point(j,.366,.14),100/z,'54616b')
    for u in (-.361,.361):
        for n in range(5):
            h=.30+n*.048
            stroke([point(u-.181,h,.15),point(u+.181,h,.15)],'63727a',39/z)
def draw_train(z,t,reflection=False):
    U=W*.5
    bob=(.006*sin(11.9*t)+.004*sin(15.73*t))*(1+.4*sin(t*2))
    def p(x,y,h):return project(z+CT*x,y,h+bob)
    def line3(a,b,col,w,a0=1):stroke([p(*a),p(*b)],col,w*F/(z+CT*a[0]),a0)
    def roofblock(u,x,w,d,h0,h1,front,side,top):
        def q(a,b,h): return p(x+d*a,u+w*b,h)
        poly([q(0,0,h0),q(0,1,h0),q(0,1,h1),q(0,0,h1)],front)
        poly([q(0,1,h0),q(0,1,h1),q(1,1,h1),q(1,1,h0)],side)
        poly([q(0,0,h1),q(0,1,h1),q(1,1,h1),q(1,0,h1)],top)
        line3((x,u,h1),(x,u+w,h1),'fae7b9',.013)
    for u in [.65]:
        for q in [L-2.26,2.26]:
            bogie(z+CT*q,u)
    # Subframe and skirt
    poly([p(0,-U+.09,.64),p(0,U-.19,.64),p(0,U-.19,.32),p(0,-U+.09,.30)],'202c3d')
    poly([p(0,U,.56),p(0,U,3.5),p(L,U,3.5),p(L,U,.59)],'8b2d36')
    poly([p(0,-U,.68),p(0,-U,3.39),p(0,U,3.4),p(0,U,.64)],'a32d2d')
    sidequad=[p(-.12,U,H),p(L+.052,U,H),p(L+.052,U,0),p(-.12,U,0)]
    quad(side_tex,sidequad)
    if not reflection:
        # moving highlights in the tall windows
        with clip([p(.15,U,H-.73),p(L-.15,U,H-.73),p(L-.15,U,H-1.85),p(.15,U,H-1.85)]):
            for off in [-4,0,3.61,9.25]:
                x=(t*1.75+off)%16-2
                for k,w,a in [(0,.7,.21),(.79,.12,.33),(.96,.27,.23)]:
                    poly([p(x+k,U,3.21),p(x+k+w,U,3.23),p(x+k+w-.93,U,1.79),p(x+k-.93,U,1.79)],'fff7cc',a)
            poly([p(.25,U,2.49),p(6,U,2.31),p(L,U,1.82),p(L,U,1.65),p(0,U,1.65)],'93d3d8',.14)
        # ironwork, side mirrors
        for x in [.26,L-.26]:
            line3((x,U,3.16),(x,U+.27,3.19),'304251',.031)
            line3((x,U+.27,3.19),(x-.11,U+.27,2.95),'2e3d51',.031)
            mx,my=p(x-.11,U+.27,2.90)
            k=F/(z+CT*x)
            box(mx-.06*k,my-.13*k,.12*k,.25*k,'172f44',r=.04*k)
            box(mx-.051*k,my-.118*k,.086*k,.193*k,'9ab5b4',r=.033*k)
            line(mx-.03*k,my-.12*k,mx+.016*k,my-.12*k,'f4e3b9',.02*k)
    # curved, ribbed roof
    for a,b,col in [(-U,-.83,'e5d9af'),(-.84,-.25,'fff0c6'),(-.26,.45,'d5d3b5'),(.43,.831,'b8bcab'),(.8,1.084,'95a4a0'),(1.06,1.21,'667e86'),(1.2,U,'3b586a')]:
        def h(v):return H-.227*(abs(v)/U)**2.2
        poly([p(0,a,h(a)),p(0,b,h(b)),p(L,b,h(b)),p(L,a,h(a))],col)
    for q in [-.73,-.55,.61,.81,1.075]:
        line3((0,q,h(q)),(L,q,h(q)),'73858d',.014)
        line3((0,q+.03,h(q+.03)),(L,q+.03,h(q+.03)),'f7ecc6',.013)
    if not reflection:
        for u in [1.3,2.3,3.2,7.85,8.75,9.66]:
            roofblock(-.41,u-.26,.82,.52,3.71,3.85,'6a7478','324958','b1baba')
            roofblock(-.48,u-.32,.96,.64,3.85,3.91,'899794','52636d','e4d4b0')
            for v in [0,1,2]:line3((u-.16+v*.11,.413,3.756),(u-.16+v*.11,.413,3.837),'141d32',.039)
        # sprung pickup shoe, diamond pantograph and insulator ceramics
        q=5.05
        roofblock(-.64,q-1.18,1.28,2.43,3.72,3.81,'465561','293949','6a8082')
        for y in [-.44,.43]:
            for x in [q-.85,q+.85]:
                for j in range(3):
                    line3((x,y-.087,3.835+j*.05),(x,y+.087,3.835+j*.05),'2d4350',.044)
                line3((x,y-.087,3.963),(x,y+.087,3.963),'d9c58f',.031)
            line3((q-.98,y,3.988),(q+.98,y,3.988),'343c44',.064)
            pieces=[(q+.08,y,4.69),(q+1.26,y,.5*(4.0+4.69)),(q+.07,y,3.99),(q-1.1,y,4.351),(q+.08,y,4.69)]
            for start,end in zip(pieces,pieces[1:]):
                line3(start,end,'26394a',.052)
                line3((start[0],start[1],start[2]+.026),(end[0],end[1],end[2]+.026),'bea26d',.012)
                dot(*p(*start),114/(z+q*CT),'253944')
        for x in [q+.06,q+.23]:
            line3((x,-.83,4.72),(x,.83,4.72),'172f40',.04)
            for sign in (-1,1):
                line3((x,.83*sign,4.72),(x,.94*sign,4.63),'1c2f3c',.032)
    if z>9.31:
        frontquad=[p(0,-U,H),p(0,U,H),p(0,U,0),p(0,-U,0)]
        quad(front_tex,frontquad)
        if not reflection:
            # One last sweep of the two suspended windscreen wipers
            sweep=smooth(1.83,2.87,t)-smooth(2.93,3.74,t)
            a=-.554+sweep*1.1
            for x in (-.53,.53):
                def arm(d,off=0):return (-.012,x+d*sin(a)+off,H-.81-d*cos(a))
                line3(arm(.01),arm(.66),'172735',.018)
                line3(arm(.013,.023),arm(.58,.016),'425159',.009)
                line3(arm(.413),arm(.879),'102637',.032)
                line3(arm(.413,.011),arm(.872,.011),'8e9283',.008)
                dot(*p(*arm(.62)),44/z,'172e42')
            for sign in [-1,1]:
                x,y=p(-.02,.85*sign,H-2.57);r=F*.18/z
                halo(x,y,4*r,'ffb936',.57)
                halo(x,y,1.4*r,'fff9d4',.87)
                shine(x,y,2.5*r,.24,.34,'fff5aa',-.13)
                shine(x,y,r*1.4,1.2,.57,'ffffda',.33)
            sparkle=pulse(t,4.35,.32)
            if sparkle>.01:
                x,y=p(0,-.89+1.57*(t-4.35),3.45)
                shine(x,y,39,.98,sparkle)
            x,y=p(0,-1.12,2.98)
            halo(x,y,F*.98/z,'ffd984',.25)
    if not reflection:
        # a little reflected light in the wake of the car
        x,y=p(L,U,.83)
        halo(x,y,57,'ff8c3a',.24)
def polework():
    for z in (62,42,26.9,12.72):
        u=-2.37
        def pt(v,h,d=0):return project(z+d,u+v,h)
        d=F/z; k=d*.109
        X,Y=pt(0,8)
        if X< -385:continue
        xx=pt(0,0)[0]
        poly([pt(-.133,0),pt(.144,0),pt(.102,8.37),pt(-.105,8.37)],grad(xx-k,Y,xx+k,Y,'f6c78a','926d55','3e505b','264752'))
        for h in [1.56,2.57,5.16,6.29,6.43,7.04,7.24,8.07]:
            line(*pt(-.124,h),*pt(.135,h),'253f4b',.043*d)
            line(*pt(-.125,h+.036),*pt(.136,h+.036),'b7ae85',.014*d)
        for h in [7.22,8.06]:
            line(*pt(-1.05,h),*pt(1.06,h),'2a4750',.064*d)
            line(*pt(-1.05,h+.04),*pt(1.06,h+.04),'a3a97b',.023*d)
            for i in [-1,-.48,.53,1.02]:
                for j in range(3):
                    line(*pt(i-.061,h+.082+.04*j),*pt(i+.061,h+.082+.04*j),'344959',.043*d)
                line(*pt(i-.051,h+.2),*pt(i+.051,h+.2),'afc8bb',.038*d)
        line(*pt(0,5.45),*pt(2.9,5.427),'264451',.054*d)
        line(*pt(0,5.48),*pt(2.9,5.46),'9d977b',.015*d)
        line(*pt(0,6.322),*pt(2.87,5.433),'294258',.035*d)
        line(*pt(0,4.979),*pt(1.01,5.435),'2b434e',.041*d)
        line(*pt(2.39,5.437),*pt(2.37,4.72),'2b4454',.014*d)
        # fuse cabinet and coiled cable
        x,y=pt(-.32,6.76)
        r=sk.Rect.MakeXYWH(x-.15*d,y,.38*d,.74*d)
        box(x-.15*d,y,.38*d,.74*d,grad(x-.14*d,y,x+.24*d,y,'dfd7ae','7c9492','33515d'),r=.046*d)
        for j in [0,.12,.67]:
            line(x-.18*d,y+j*d,x+.24*d,y+j*d,'324c59',d*.047)
        ell(x+d*.54,y+d*.48,.17*d,.26*d,'29404a',.86,d*.024)
        stroke([pt(0,7.26),(*pt(1.06,7.6),*pt(.32,6.3)),(*pt(.8,5.6),*pt(0,5.65))],'294555',d*.021)
    # sagging feeder wires
    for i,(offset,h,a) in enumerate([(-1,8.25,.88),(.53,8.25,1),(1.02,7.41,.72),(-.48,7.41,.55)]):
        for z1,z2 in [(12.72,26.9),(26.9,42),(42,62),(62,86)]:
            p1=project(z1,-2.37+offset,h)
            p2=project(z2,-2.37+offset,h)
            q=.5*(p1[0]+p2[0]),.5*(p1[1]+p2[1])+(p2[0]-p1[0])*(.072+.014*sin(i))
            stroke([p1,(*q,*p2)],'253e51',max(.66,26/z1),a)
    # constant height contact wire with regular hangers
    stroke([project(8,0,4.72),project(82,0,4.72)],'213e4c',1.8,.94)
    for z1,z2 in [(8,12.72),(12.72,26.9),(26.9,42),(42,62),(62,86)]:
        pts=[]
        for j in range(21):
            k=j/20; z=lerp(z1,z2,k)
            h=5.41-.39*(sin(k*pi)**.87)
            pts.append(project(z,0,h))
            if j%4==0:stroke([project(z,0,h),project(z,0,4.72)],'2c4756',1.05,.91)
        stroke(pts,'2a4753',1.4,.93)


# Hydrangeas. A domed inflorescence consists of small four-sepal florets.
HUES=[
    ['22295d','394e9c','526ed5','8ba8ff','b9d9ff','f6fbf3'],
    ['20336a','355ba4','488cca','62baf0','addef9','f2fcf1'],
    ['342764','5b439b','866acf','bca0f6','e6cbff','fff1f6'],
    ['562d5d','944276','c05b92','e790b0','ffc3d3','fff2df'],
    ['164865','408087','7db79a','a5dcad','d9f0c9','fffbd9'],
    ['332657','583c7e','81538c','bb88c3','e3abd6','ffdfef'],
    ['273462','364c86','728aca','a6bbea','d6e5fc','fffceb']]
LEAF_PALETTES=[
    ['092941','0d4850','167266','529455','cfe576'],
    ['0d3247','16505a','217962','77ad4e','ecf37e'],
    ['102b47','0d3e54','13605d','339778','85cd77'],
    ['0e3347','0d5d56','359151','9fc649','f7f397'],
    ['102840','10374d','105658','1a766d','6ab07c']]
def ramp(colors,t):
    t=clamp(t)*(len(colors)-1)
    i=int(min(len(colors)-2,t))
    return mix(colors[i],colors[i+1],t-i)
def droplet(x,y,r,cold='#1f5150',shiny=.76):
    with tr(x,y,sx=r):
        cold=cold.strip('#') if type(cold)==str else cold
        ell(.07,.4,.97,.94,cold,.61,sm=.24 if r>=3 else 0)
        dot(0,0,1,radial(-.18,-.27,1.28,rgba(cold,.15),rgba(cold,.51),rgba(cold,.76),rgba('ccfaca',.9)))
        ell(-.33,-.45,.37,.22,'f8ffff',shiny)
        dot(-.43,-.49,.18,'ffffff',.98)
        stroke([(.17,.82),(.61,.72,.82,.32)],'d3ffe7',.19,.82)
def floret(x,y,size,angle,foreshorten,rampcol,key,R):
    with tr(x,y,angle,size,size*foreshorten):
        for i in range(R.choice([4,4,4,4,4,5])):
            with tr(.0,0,(i+R.uniform(-.145,.145))*pi/2,R.uniform(.74,1.12),R.uniform(.85,1.17)):
                t=R.uniform(-.094,.075)+key
                s=R.uniform(-.18,.18)
                edge=R.uniform(.94,1.2)
                v=R.uniform(.42,.62)
                w=R.uniform(.48,.67)
                petal=path([(0,0),(-v*.42,-.12,-v,-.34,-v,-.6),(-v,-.87,-.17,-1.03,s,-edge),(w*.61,-1.12,w,-.84,w,-.60),(w,-.36,w*.53,-.24,0,0)])
                with tr(.036,.09):poly(petal,ramp(rampcol,t-.31),.82)
                poly(petal,grad(-.22,.06,.07,-edge,ramp(rampcol,t-.13),ramp(rampcol,t+.035),ramp(rampcol,t+.112)))
                poly([(0,-.03),(-v*.65,-.52,s,-edge*.94),(-.12,-.44,.14,-.29)],ramp(rampcol,t-.14),.34)
                stroke([(0,-.05),(.045,-.62,s,-.9*edge)],ramp(rampcol,t+.21),.027,.68)
                if key>.34 and R.random()<.63:
                    stroke([(-v*.8,-.77),(-v*.65,-.93,s,-edge),(s+.19,-1.04,w*.65,-.91)],ramp(rampcol,t+.26),.05,.76)
        dot(0,.035,.13,ramp(rampcol,key-.21))
        dot(0,0,.094,'ffeeb5' if key>.52 else 'bbdde4')
        for j in range(3):
            dot(.101*sin(tau*j/3),.101*cos(tau*j/3),.04,'fffdba' if key>.56 else 'a5cae2')
def hydrangea(kind,seed,m=1.22):
    s=surface(266,266,m)
    R=Random(seed)
    colors=HUES[kind]
    with painton(s,m,x=133,y=134):
        ball=R.uniform(.84,1.04)
        with tr(0,0,sx=1,sy=ball):
            dot(0,0,92,radial(-45,-47,157,colors[3],colors[1],colors[0]))
            # clustered silhouette
            for j in range(53):
                ang=j*2.4
                d=R.uniform(80,92)
                x,y=d*cos(ang),d*sin(ang)
                dot(x,y,R.uniform(9,17),ramp(colors,.31-.21*y/100-.084*x/100))
            n=R.randint(101,137)
            sepals=[]
            for j in range(n):
                z=(j+.5)/n
                d=96*sqrt(1-z*z)
                a=j*2.399964+R.uniform(-.073,.073)
                x,y=d*cos(a)+R.uniform(-4,4),d*sin(a)+R.uniform(-4,4)
                # light, ambient occlusion, and translucency along the rim
                strength=(-.43*x-.72*y)*.01+.39*z
                rim=(1-z)**3*max(0.,-.003*x-.006*y)
                key=.274+.435*strength+R.uniform(-.095,.106)+.27*rim
                key+=.04*sin(x*.089+y*.072)
                angle=a-pi*.48
                sepals.append((x,y,R.uniform(12,18.3),angle,R.uniform(.57,.69)+z*.46,key))
            for x,y,sz,a,b,key in sepals:
                floret(x,y,sz,a,b,colors,key,R)
            for i in range(39):
                x,y,sz,a,b,key=R.choice(sepals)
                x+=R.uniform(-9,9);y+=R.uniform(-7,7)
                droplet(x,y,R.uniform(.59,2.68),colors[0],.91)
                if i<5 and key>.55:shine(x-.71,y-.8,R.uniform(3,7),.86,.76)
    return warp(s.makeImageSnapshot(),1.43*m,seed*3+7)
def leaf(kind,seed,m=1.25):
    s=surface(240,194,m)
    colors=LEAF_PALETTES[kind]
    R=Random(seed)
    length=192
    pts=[]
    bend=R.uniform(-.42,.5)
    fat=R.uniform(.84,1.12)
    top=R.uniform(.68,.87)
    back=R.uniform(.29,.58)
    def mid(x):
        return (x,bend*54*sin(pi*x/length))
    def edge(t,sign):
        x=t*length
        r=sin(t*pi)**.84*(1.42-.94*t)
        return (x,mid(x)[1]+sign*58*r*fat)
    with painton(s,m,x=22,y=95):
        stroke([(-22,-bend*19),(*mid(72),*mid(146))],ramp(colors,.4),4.7)
        for side in [-1,1]:
            pts=[(0,0)]
            strength=top if side==-1 else back
            for j in range(1,24):
                t=j/24.0
                x,y=edge(t,side)
                tooth=R.uniform(2,6.7)*sin(t*pi)**.59
                pts.extend([(x-3,y-side*1.6),(x+2,y+side*tooth)])
            pts.extend([(length,0),(length*.75,bend*39,length*.25,bend*39,-1,-side*.7)])
            sidecolor=ramp(colors,strength)
            poly(pts,grad(0,0,length,-3,mix(colors[0],colors[1],.5),ramp(colors,strength*.8),sidecolor,mix(sidecolor,colors[-1],.41),pos=[0,.44,.88,1]))
            with clip(pts):
                for j in range(1,11):
                    t=j/11
                    ex,ey=edge(t,side)
                    r=t*.74
                    x,y=mid(r*length)
                    xm,ym=mid(r*length+29)
                    poly([(x,y),(xm,ym+side*9,ex-22,ey-side*12,ex,ey),(ex+20,ey+side*20),(xm+10,ym+side*6,x+6,y)],ramp(colors,strength+R.uniform(.04,.28)),.48)
                    stroke([(x,y),(xm,ym+side*9,ex-22,ey-side*12,ex,ey)],ramp(colors,strength+.28),R.uniform(.64,1.27),.58)
                    for k in [0,.31]:
                        qx=lerp(x,ex,.42+k);qy=lerp(y,ey,.34+k)
                        stroke([(qx,qy),(qx+2,qy+side*10,qx+7,qy+side*23)],ramp(colors,strength+.17),.63,.68)
                for i in range(31):
                    x=R.uniform(5,176)
                    y=mid(x)[1]+side*R.uniform(14,58)
                    ell(x,y,R.uniform(1.1,7.2),R.uniform(.44,3),ramp(colors,strength+.32),R.uniform(.09,.35))
            stroke(pts[:46],mix(sidecolor,'add975',.57),1.77 if side==-1 else 1.12,.81 if side==-1 else .44)
        stroke([(-3,0),(length*.25,bend*39,length*.75,bend*39,length,0)],ramp(colors,.81),1.68,.87)
        for i in range(R.randint(6,13)):
            x=R.uniform(11,184)
            a=R.uniform(-.81,.86)
            y=lerp(mid(x)[1],edge(x/length,1 if a>0 else -1)[1],abs(a))
            droplet(x,y,R.uniform(.88,3.15) if i>1 else R.uniform(4,7),colors[0])
    return warp(s.makeImageSnapshot(),1.7*m,seed+342)
def flower_at(i,x,y,r,theta=0,k=1):
    texture=petals[i]
    with tr(x,y,theta,r/100,r/100*k):
        img(texture,-133,-133,266,266)
def leaf_at(i,x,y,length,theta,b=1):
    texture=leaves[i]
    with tr(x,y,theta,length/192,length/192*b):
        img(texture,-22,-95,240,194)
def plants_init():
    global petals,leaves
    leaves=[leaf(i%5,i*47+2) for i in range(15)]
    petals=[hydrangea(i%7,i*28+862) for i in range(21)]
    report('Botanical textures')


# The ballast has been set into a wet cobbled lane. A horizontal camera move
# is an affine shear on this plane, with inverse depth linear in screen x,y.
def groundmatrix(shift):
    k=103/(F/CT)
    f=shift/(9500+k*26000)
    return sk.Matrix.MakeAll(1-f*k,f,f*(k*VP-VY),0,1,0,0,0,1)

def damp_road():
    s=surface(1740,960)
    R=Random(23)
    with painton(s,x=270,y=-390):
        box(-278,370,1796,1034,grad(590,458,813,1165,'487787','77abb3','85bbb7','507a87','2c546d'))
        halo(269,976,804,'fff2b8',.74,1.14)
        halo(382,955,253,'fffdd8',.87,1.96)
        for i in range(5200):
            x=R.uniform(-267,1468);y=R.uniform(391,1347)
            q=(y-285)*.001
            r=R.random()
            col=R.choice(['376a76','406679','b2d9d0','41717c','fffbd8','55869a'])
            ell(x,y,(R.uniform(1,104) if i%5 else 4)*q,R.uniform(1,6)*q,col,R.uniform(.013,.19))
        for x in (-86,775,1152):
            y=baseY(x,-2.35)
            box(x-4,y,10,1040,'2a495f',.36)
            box(x-8,y,6,1060,'ffdf9d',.22)
        # irregular longitudinal pavement seams and drainage
        for boundary in [-2.62,-2.01,-1.22,-.92,-.45,0,.45,.92,1.22,1.96,2.5,3,3.56,4.05]:
            railway_line(boundary,0,'46677a',.016,.33)
            railway_line(boundary-.018,0,'fffaca',.013,.42)
        for n in range(96):
            z=8+.61*n
            for j in (-5,-3,-1,1,3,5,7):
                u=j*.28
                v=u+.58
                if R.random()<.38:
                    stroke([project(z,u),project(z,v)],'294b5e',22/z,.29)
        # Shadow at both verges
        for j in range(13):
            railway_line(-2.68,0,'13334b',j*.128,.113)
            railway_line(4.38,0,'19374a',j*.146,.115)
        for j in range(420):
            x=R.uniform(-250,1450);u=R.choice([-2.15,4.14]); k=(1860-x)*.00069
            y=baseY(x,u)+R.uniform(-67,74)*k
            ell(x,y,k*R.uniform(1,54),k*R.uniform(3,18),'143549',R.uniform(.09,.34))
    base=bgra(s.makeImageSnapshot());h,w=base.shape[:2]
    # Patches of open water and the sheen of pebbles.
    flecks=field(h,w,[(3*S,1.7*S,1.),(1.5*S,S,.72)],46)
    b=[(181*S,91*S,1),(49*S,23*S,.59),(22*S,12*S,.29),(13*S,4*S,.2),(6*S,1.93*S,.13)]
    puddle=field(h,w,b,968)+flecks*.052
    wet=np.clip((puddle+.26)*6.8,0,1)
    edges=np.exp(-((puddle+.20)*21)**2)
    luma=flecks*(3+7*(1-wet))+edges*38
    for k,color in enumerate([96,75,49]):
        base[:,:,k]=np.clip(color+(base[:,:,k].astype(np.float32)-color)*(.52+.52*wet)+luma,0,255)
    b=asimg(base)
    s=surface(1740,960)
    with painton(s,x=270,y=-390):
        img(b,-270,390)
        for u in [-.681,.681]:
            railway_line(u,0,'496473',.254)
            railway_line(u+.115,0,'d8e4cf',.024,.86)
            railway_line(u,0,'1f384c',.172)
            railway_line(u-.02,0,'121f33',.109)
            railway_line(u+.035,.02,'afc1bc',.079)
            railway_line(u+.029,.028,'f7e3b5',.051)
            railway_line(u+.051,.029,'ffffe4',.017)
            for j in range(49):
                z=8+.86*j
                for u0 in (u-.123,u+.117):
                    poly(ground_quad(u0-.043,u0+.048,.03,z,z+.119),'2a3647')
                    dot(*project(z+.054,u0,.04),30/z,'8da0a0')
                    dot(*project(z+.056,u0,.049),15/z,'c9d3c0')
        for j in range(770):
            x=R.uniform(-250,1450);u=R.choice([R.uniform(-2.45,-1.45),R.uniform(2.25,4.2)])
            y=baseY(x,u)
            q=(1860-x)*.00058*R.uniform(.29,1.6)
            ell(x,y,4*q,2*q,'243d4d',.34)
            ell(x,y-q,3.2*q,1.4*q,R.choice(['526979','768882','405761','fad193','475761']),.57)
        # Gloss on the rail and flecks of reflected daylight
        for i in range(380):
            x=R.gauss(357,120);y=baseY(x,R.uniform(-1.43,3.45))
            ell(x,y,R.uniform(1.1,20),R.uniform(.36,1.35),'fffde8',R.uniform(.27,.91))
        railway_line(-2.62,0,'375469',.39)
        railway_line(-2.62,.046,'f7c894',.19)
        for j in range(83):
            z=8+.61*j
            poly(ground_quad(-2.84,-2.45,0,z,z+.60,.133),'354955')
        # fallen leaves and stray sepals
        for j in range(107):
            x=R.uniform(-225,1430)
            y=baseY(x,R.choice([R.uniform(-2.1,-1.23),R.uniform(2.6,4.15)]))
            scale=(y-240)*.00111
            with tr(x,y,R.uniform(-.59,.5),scale,scale*.65):
                ell(0,3,7,4,'183048',.55)
                poly([(-7,0),(-3,-4,3,-7,9,-2),(3,4,-3,5,-7,0)],R.choice(['d4a356','588c49','719259','879cd8','b8affa','f6db8a']))
                line(-5,1,6,-1,'ffe8be',.78,.77)
    return s.makeImageSnapshot()
def init_road():
    global road,watermap,watershadow
    road=damp_road()
    width,height=1200,890
    d=field(height,width,[(97,9,.71),(36,3,1.37),(8,1.7,.96),(28,31,1)],438)
    k=field(height,width,[(81,16,1.09),(35,4,1.28),(8,1.5,.69),(22,29,1)],234)
    x=np.arange(width,dtype=np.float32)+d*1.46
    y=np.arange(height,dtype=np.float32)[:,None]+k*2.36
    watermap=cv2.convertMaps(x,y,cv2.CV_16SC2)
    watershadow=field(height,width,[(89,16,.22),(56,5,.11),(6,2,.18)],732)
    watershadow=np.clip(.84+watershadow,0,1.1)[:,:,None]
    report('Wet lane')
def draw_road(t,z):
    c.save();c.concat(groundmatrix(SHIFT));img(road,-270,390);c.restore()
    for u in (-.681,.681):
        x=275+174*sin(t*.62+u*.49)
        y=baseY(x,u)-2.3
        with tr(x,y,-.352):
            halo(0,0,167,'fffac7',.84,.125)
            line(-95,0,76,0,'fffeee',1.7,.84)
            shine(0,-1,18,.86,.5+.32*sin(t*2+u),'fffce3',.45)
    # underside reflection, rendered separately through the rippled film
    global project
    real=project
    ss=surface(1200,890,1)
    with painton(ss,1,y=-413):
        def mirrored(z,u=0,h=0):return real(z,u,-h)
        project=mirrored
        try:draw_train(z,t,True)
        finally:project=real
    refl=cv2.GaussianBlur(bgra(ss.makeImageSnapshot()),(7,21),1.95,sigmaY=5.9)
    warped=cv2.remap(refl,*watermap,cv2.INTER_LINEAR)
    warped=np.clip(warped*watershadow,0,255).astype(np.uint8)
    img(asimg(warped),0,413,1200,890,a=.78)
    # occlusion under bogies and the warm pools from the headlamps
    for j in range(6):
        poly(ground_quad(-1.22-j*.046,1.28+j*.068,0,z-.068*j,z+CT*L+.155*j),'112039',.194)
    poly(ground_quad(-1.21,1.23,0,z+.13,z+CT*L),'101c31',.6)
    if z>10:
        for v in [-.85,.85]:
            x,y=project(z-.85,v)
            halo(x,y,972/z,'ffbe56',.77,.96)
            halo(x,y+41,590/z,'ffb339',.72,3.71)
            for j in range(11):
                ell(x+4*sin(j*3),y+9*j,4+5*sin(1.9*j)**2,2.5,'fff4a3',.45)
    # Match a falling bead to the near track puddle
    for ix,when in ((0,3.83),(1,8.47),(3,4.62),(4,1.35),(5,6.73),(8,7.96)):
        x,y=ends[ix]
        a=-.089+.013*sin(t*1.46)+.009*sin(t*3.14)
        X=SHIFT/12.8+x+18
        Y=baseY(X,1.53)
        elapsed=t-when
        q=elapsed-(-41+sqrt(41*41+4*675*(Y-y-x*sin(a)-5)))/(2*675)
        if 0<q<1.08:
            for j in range(3):
                r=q-j*.095
                if r<0:continue
                k=69*r**.67
                ell(X,Y,k,.24*k,'22556a',.8*(1-r/1.08),1.5)
                ell(X,Y-1.3,k,.24*k,'fffbd4',.91*(1-r/1.08),1.4)
            if q<.23:
                u=q/.23
                for j in range(6):
                    yy=Y-73*u*(1-u)*(.71+.41*sin(1.6*j))
                    dot(X+(j-2.5)*11*u,yy,2.33*(1-u),'ffffe8')
    for j in range(13):
        seed=Random(987+j)
        pz=seed.uniform(10.6,32.6)
        u=seed.uniform(1.14,3.66)
        X,Y=project(pz,u)
        phase=(t+seed.random()*4.7)%4.7
        if phase<1.57:
            for k in range(3):
                b=phase-k*.162
                if b<=0:continue
                r=F/pz*(.02+.47*b**.65)
                ell(X,Y,r,r*.27,'234d6a',.61*(1-b/1.6),1.6)
                ell(X,Y-1.3,r,r*.27,'fffee7',.75*(1-b/1.6),1.04)
            if phase<.26:
                for k in range(4):
                    f=phase/.26
                    dot(X+f*(k-1.6)*11,Y-43*f*(1-f)*(1+.41*sin(k)),1.7*(1-f),'fffde9')


# Verges. The far border hugs the retaining wall, the closer plants each
# have an anchor, a depth, and a spring response to the passing trolley.
def wall():
    s=surface(1630,669)
    R=Random(293)
    with painton(s,x=216,y=-265):
        def back(z,h):return project(z,-2.71,h)
        poly([back(9,0),back(52,0),back(52,.56),back(9,.56)],'314453')
        for z in np.arange(52,9,-.91):
            z=float(z)
            q=F/z
            x,y=back(z,0)
            for j in range(2):
                v=z-j*.455
                poly([back(v,.026),back(v-.448,.026),back(v-.448,.441),back(v,.441)],R.choice(['527273','647c75','677a75','415e66']))
                stroke([back(v,.395),back(v-.41,.395)],'bae0c7',.016*q,.86)
            poly([back(z,.41),back(z+.922,.41),back(z+.922,.497),back(z,.497)],'a29778')
            stroke([back(z,.493),back(z+.93,.493)],'ffdd9b',.036*q)
            # weathered iron railing
            for dh in [.975,1.415]:
                stroke([back(z,dh),back(z+.92,dh)],'1d4655',q*.039)
                stroke([back(z,dh+.023),back(z+.92,dh+.023)],'c2ceac',q*.011)
            stroke([back(z,.43),back(z,1.47)],'285460',q*.041)
            dot(*back(z,1.47),q*.038,'386065')
            dot(*back(z,1.49),q*.023,'ffe1ab')
            ell(x,y-.67*q,.48*q,q*.489,'17455a')
        for z in np.arange(49,9,-.72):
            z=float(z)
            x,y=back(z,0)
            if x>1494 or x< -387:continue
            k=F/z
            a0=1.17+.29*sin(z*.79)+.13*sin(z*2.06)
            grass(x,y-.46*k,.55*k,.72*k,R,['568649','85a551','1f685a','73a554'])
            for i in range(17):
                ix=x+R.uniform(-.33,.33)*k
                iy=y-R.uniform(.42,a0)*k
                q=R.uniform(.33,.76)*k
                leaf_at(R.randrange(15),ix,iy,q,R.uniform(-3.3,.75),R.uniform(.46,1.12))
            if R.random()<.96:
                j=R.choice([0,0,1,1,2,2,3,5,6])
                flower_at(j+7*R.randrange(3),x,y-a0*k,k*R.uniform(.22,.38),R.uniform(-.52,.52),R.uniform(.74,1.07))
            if R.random()<.58:
                flower_at(R.choice([0,1,2,5,9,15,16,19]),x-k*.23,y-.79*k,k*.235,R.uniform(-.6,.6))
            for k2 in range(5):
                leaf_at(R.randrange(15),x+R.uniform(-.3,.3)*k,y-.54*k,R.uniform(.17,.46)*k,R.uniform(-1.5,3.2),R.uniform(.46,1.14))
        halo(248,566,475,'ffe795',.26,.72)
    return s.makeImageSnapshot()
def slopeBorder(x):
    nodes=[(-461,854),(-230,854),(-107,906),(-32,976),(86,1047),(208,1086),(341,1086),(509,1012),(652,944),(771,846),(895,804),(1000,765),(1133,636),(1304,558),(1503,414),(1802,270)]
    for (a,b),(d,e) in zip(nodes,nodes[1:]):
        if x<=d:return lerp(b,e,(x-a)/(d-a))
    return 450
def nearbed():
    s=surface(1820,1036,1.2)
    R=Random(963)
    with painton(s,1.2,x=291,y=-347):
        pts=[(x,slopeBorder(x)+14) for x in range(-307,1560,30)]
        poly(pts+[(1560,1475),(-304,1475)],grad(770,748,1087,1265,'0c494b','102c44','0b3144'))
        for x in range(-272,1484,18):
            y=slopeBorder(x)
            k=clamp((y-330)/619)+.29
            for j in range(14):
                xx=x+R.uniform(-37,37)*k
                yy=y+R.uniform(14,154)*k
                leaf_at(R.randrange(15),xx,yy,R.uniform(34,86)*k,R.uniform(-pi-.3,.31),R.uniform(.58,1.11))
            if R.random()<.39:
                flower_at(R.choice([0,1,2,7,8,9,11,13,14,16,17]),x,y+R.uniform(9,72)*k,R.uniform(16,47)*k,R.uniform(-.56,.51))
        for i in range(540):
            x=R.uniform(-259,1474); y=slopeBorder(x)
            if y<1240:
                leaf_at(R.randrange(15),x,R.uniform(y+112,1392),R.uniform(58,132),R.uniform(-pi,.7),R.uniform(.66,1.15))
        halo(412,972,390,'fff6b9',.33,.74)
    return s.makeImageSnapshot()
def bouquet(hue,seed,r,lush,soft=0):
    s=surface(532,514,max(.43,r*.009))
    R=Random(3201+seed)
    with painton(s,max(.43,r*.009),x=266,y=238):
        halo(11,87,201,'061f35',.84)
        line(19,236,0,0,'387453',6)
        # big toothed leaves flare out from underneath the flower
        for j in range(8):
            ang=-3.01+j*.52+R.uniform(-.3,.3)
            if -2.1<ang<-.94:continue
            x=R.uniform(-24,28)
            y=R.uniform(34,95)
            leaf_at(R.randrange(15),x,y,R.uniform(106,218),ang,R.uniform(.48,1.05))
        if lush:
            for j in range(3):
                x=R.choice([-1,1])*R.uniform(13,83)
                y=R.uniform(102,166)
                leaf_at(R.randrange(15),x*.22,y,153,pi+R.uniform(-.7,.4) if x<0 else R.uniform(-.8,.43))
        halo(13,32,149,'131d40',.87)
        halo(17,45,156,'062033',.91)
        flower_at(hue+7*(seed%3),0,0,R.uniform(89,106),R.uniform(-.51,.43),R.uniform(.83,1.09))
        if lush:
            x=R.choice([-1,1])
            leaf_at(R.choice([1,3,8,10,12]),x*41,140,154,-2.24 if x<0 else -.971,.86)
    return blur(s.makeImageSnapshot(),soft)
def layer_plants_init():
    global farwall,nearbed_tex,bunches
    farwall=wall();nearbed_tex=nearbed()
    bunches=[]
    # x, y, radius, floret palette, optical depth, overlap
    cards=[
        (1396,542,38,1,25,0),(1341,576,33,2,24,0),(1253,632,45,3,23,1),
        (1171,634,45,1,21,0),(1097,719,40,6,20,0),(1009,756,53,2,18,0),
        (950,808,49,0,17,1),(864,852,48,4,17,0),(803,890,41,2,15,1),
        (697,956,53,1,14,0),(632,1030,60,0,13,0),(528,1114,57,5,12,1),
        (385,1139,35,1,10,0),(257,1126,51,2,10,0),(115,1080,46,6,11,0),
        (40,1007,53,3,10,1),(-118,963,59,0,10,0),(-223,876,57,2,9,0),
        (1391,651,74,2,16,1),(1270,702,74,0,16,0),(1152,756,84,1,15,1),
        (908,927,58,2,13,0),(781,1004,75,0,11,1),(721,1134,67,6,11,0),
        (573,1191,66,2,10,0),(463,1279,90,1,9,1),(82,1168,86,1,9,1),
        (-79,1033,89,2,7.9,0),(-205,975,101,1,8,0),
        (1330,839,81,5,10,0),(1192,985,79,3,9,0),(1020,847,105,0,11,1),
        (924,1101,99,1,8,1),(697,1321,125,2,7,0),(291,1261,91,0,6.6,1),
        (-13,1241,122,0,6.8,1),(-249,1179,129,2,6.5,1),
        (1256,1117,151,2,6.4,1),(1060,1280,132,0,6.6,1),(-161,1276,156,6,5.6,1)]
    for i,(x,y,r,hue,d,lush) in enumerate(cards):
        soft=.0 if d>=7 else (7.61-d)*1.9
        bunches.append((bouquet(hue,i,r,lush,soft),x,y,r,d))
    report('The two hedges')
def bush_frame(t,z):
    # Slightly compressed leaves along the train's passing pressure wave.
    c.save();c.concat(groundmatrix(SHIFT*.91));img(nearbed_tex,-291,347,1820,1036);c.restore()
    for i,(b,X,Y,r,d) in enumerate(bunches):
        x=X+SHIFT/d
        if x>1225+2.7*r or x< -31-2.7*r:continue
        wave=pulse(z,wrdepth(x,0)-2.37,4.15)
        wind=sin(2.17*t-(-.006*x)+i*.41)*.58+sin(1.36*t+i*1.65)*.42
        w2=wind-.91*wave+.41*sin(i+t*6.9)*wave
        a=w2*(.073 if d<10 else .044)
        y=Y+.036*r*sin(2.71*t+i)+wave*(2+.017*r)
        with tr(x,y+1.71*r,a,r/100):
            img(b,-266,-409,532,514)
            if i%3==1 or d<11:
                q=pulse(t,(i*2.39+2.1)%10,.284)
                if q>.014:shine(-43,-224,19+4*sin(1.2*i),1,q,twist=.24*t)
    halo(274,1071,331,'ffe2a4',.14+.055*sin(t),.78)



def twigtip(x,y,length,a,r,k):
    with tr(x,y,rot=a,sx=length/60,sy=length/60*r.uniform(.44,1)):
        tint=mix('114552','6fa746',k)
        tip=mix('227464','d8ed61',k)
        p=[(0,0),(13,-11,29,-20,62,0),(37,6,31,17,0,0)]
        poly(p,grad(1,1,58,1,tint,tip))
        poly([(0,0),(17,2,44,-4,62,0),(24,0,20,15,0,0)],'fff08a',.14+.17*k)
        stroke([(3,0),(43,-4,60,-.7)],'f4e97a',.86,.55)
        if k>.66:stroke([(5,3),(15,11,38,11,59,.1)],'fff8a9',1.33,.84)
def canopy():
    s=surface(699,579,1.48)
    r=Random(412)
    ends=[]
    with painton(s,1.48,x=312,y=206):
        # A branch shot against the clearing sky
        for x,y,rad in [(-153,-34,138),(19,-17,88),(76,23,82),(162,35,57),(-27,92,91),(-72,164,102),(-89,244,44)]:
            cluster(x,y,rad,['083145','155351','539643','b0cd51'],r)
        poly([(-317,62),(-132,37,-71,69,8,59),(68,38,147,61,234,87),(129,63,93,37,11,55),(-48,35,-142,-2,-309,-5)],'163745')
        poly([(-245,46),(-81,46,12,57),(-113,61,-129,64,-242,56)],'5f764a',.91)
        for j,(a,b,endX,endY,d) in enumerate([(-108,84,41,224,59),(-97,137,39,273,36),(-160,36,-41,289,44),(-31,53,147,147,37),(63,55,226,126,52),(85,53,277,72,48),(112,53,211,25,45),(143,54,254,21,43),(-62,84,124,209,42),(18,48,119,-9,52),(-110,65,63,78,59)]):
            x1,y1=(a+endX)*.5+19,b+r.uniform(-32,32)
            stroke([(a,b),(x1,y1,endX,endY)],'314640',r.uniform(2.2,4.6))
            for n in range(7):
                k=.17+n*.118
                px=(1-k)**2*a+2*(1-k)*k*x1+k*k*endX
                py=(1-k)**2*b+2*(1-k)*k*y1+k*k*endY
                for side in [-1,1]:
                    angle=atan2(endY-b,endX-a)+side*r.uniform(.48,1.49)
                    length=d*r.uniform(.65,1.24)
                    X=px+cos(angle)*length*.35
                    Y=py+sin(angle)*length*.35
                    stroke([(px,py),(X,Y)],'41604a',1.67)
                    twigtip(X,Y,length,angle,r,clamp(.11+.64*k+r.uniform(-.39,.42)))
            angle=atan2(endY-y1,endX-x1)
            twigtip(endX,endY,d,angle,r,.87)
            ends.append((endX+.936*cos(angle)*d,endY+.937*sin(angle)*d))
        for j in range(210):
            X=r.uniform(-214,192);Y=r.uniform(-62,96)
            if X+Y*.83>189:continue
            twigtip(X,Y,r.uniform(17,58),r.uniform(-pi,pi),r,r.uniform(0,.77))
        halo(233,149,180,'ffda71',.38)
    return blur(warp(s.makeImageSnapshot(),1.31,103),.81),ends
def branchframe(t):
    # The canopy and its beads swing in the same local coordinate frame
    def loc(t):
        return -.089+.013*sin(t*1.46)+.009*sin(t*3.14)
    shift=SHIFT/12.8
    a=loc(t)
    with tr(shift,0,rot=a):
        img(overhang,-312,-206,699,579)
        for j,(x,y) in enumerate(ends):
            if j not in (0,1,3,4,5,8):continue
            at={0:3.83,1:8.47,3:4.62,4:1.35,5:6.73,8:7.96}[j]
            life=t-at
            k=1 if life<0 else smooth(.14,2.4,life)
            if k>.01:
                r=k*(4.3+.62*cos(j))
                with tr(x,y,rot=-a):
                    poly([(-r*.63,-1),(r*.64,-1),(r*.79,r*2.4),(-r*.67,r*2.4)],'83c8a1',.77)
                    droplet(0,r*1.17,r,'307677')
                    if k>.85:
                        glow=pulse(life,-.146,.166)+.12*(sin(4*t+j)+1)
                        shine(-.3*r,.57*r,18,.87,glow)
            if 0<life<1.45:
                X=x+life*18
                Y=y+5+life*41+life**2*675
                if Y+x*sin(a)>baseY(shift+X,1.53):continue
                with tr(X+sin(a)*Y,Y,rot=-a):
                    f=clamp(life*5)
                    line(0,-20*f,0,2,'fffff5',3,.48)
                    ell(0,-7*f,3.5,5+f*8,'aedcda',.72)
                    droplet(0,0,4.1,'739eac')
                    if life<.37:shine(-.5,-1,13,1-life*.8,.68)
def beams(t):
    x=SUN[0]+SHIFT/211;y=SUN[1]
    # Light passing through thin sea haze
    strength=.22+.55*smooth(1.3,5,t)-.48*smooth(5.7,7,t)+.55*smooth(7.6,9.75,t)
    halo(x,y,301,'fff5be',strength*.42)
    halo(x,y,117,'fffbd9',.43)
    for i,(angle,w) in enumerate([(.31,.081),(.5,.036),(.542,.015),(.67,.056),(.795,.168),(-.193,.04),(-.124,.092)]):
        alpha=(sin(i*1.56+t*.75)*.02+.071)*strength
        a=angle+.021*sin(1.37*t+i)
        poly([(x-22,y-7),(x+34,y-22),(x+(a+w)*1100,y+1100),(x+a*1100,y+1100)],grad(x,y,x,y+994,rgba('fffbd1',.36),rgba('fff2b2',.92),rgba('ffe49a',0)),alpha)
    # Suspended drops lit briefly as they fall off the trees
    r=Random(270)
    for j in range(62):
        x=r.uniform(-182,1315)+SHIFT/r.uniform(7,16)+4*sin(t*.79+j)
        y=r.uniform(345,1295)+sin(t*.53+j)*4.2
        k=r.uniform(1.2,7.6)
        life=pulse(t,r.uniform(0,10),r.uniform(.12,.6))
        if life<.05:continue
        if y>780 or x>1000 or x<130:
            halo(x,y,k*3.3,'fff6b8',life*.69)
            dot(x,y,k*.51,'fff6d7',.88*life)
            if j%4==0:shine(x,y,k*2.23,.88,life*.74)
def post_init():
    global vignette,emulsion,grade
    x,y=np.meshgrid(np.arange(1200,dtype=np.float32),np.arange(1200,dtype=np.float32))
    r=((x-560)/841)**2+((y-581)/813)**2
    vignette=(1-np.clip(r-.14,0,.88)**1.6*.276)[:,:,None]
    # A fine, fixed paper grain to tie the painted and enamel surfaces together.
    emulsion=(field(1200,1200,[(1,1,1.32),(2.42,2.1,.84),(7,8,.38),(19,28,.43)],221))[:,:,None]
    xp=np.arange(256)
    knots=[0,42,89,138,186,223,255]
    grade=np.empty((1,256,3),np.uint8)
    for i,q in enumerate([[4,39,90,139,191,223,255],[3,36,84,141,191,230,255],[4,34,88,142,196,234,255]]):
        grade[0,:,i]=np.interp(xp,knots,q)
def gradeframe(frame):
    frame=cv2.cvtColor(frame,cv2.COLOR_BGRA2BGR)
    frame=cv2.LUT(frame,grade)
    # Small halation radius above the sea and around the front lamps
    small=cv2.resize(frame,(400,400),interpolation=cv2.INTER_AREA)
    bright=cv2.subtract(small,(179,179,179,0))
    hot=cv2.GaussianBlur(bright,(17,17),3.4)
    bloom=cv2.resize(hot,(1200,1200))
    f=cv2.addWeighted(frame,1.,bloom,.206,0)
    return np.clip(f*vignette+emulsion+.54,0,255).astype(np.uint8)


def init():
    global sky_tex,cloud_tex,village_tex,front_tex,side_tex
    front_tex=enamel_front()
    side_tex=enamel_side()
    sky_tex=make_sky()
    cloud_tex=make_clouds()
    village_tex=village()
    report('Bay, village and carriage')
    plants_init()
    layer_plants_init()
    init_road()
    global overhang,ends
    overhang,ends=canopy()
    post_init()
    for im in [road,farwall,nearbed_tex,overhang]+[b[0] for b in bunches]:
        large_maps[im.uniqueID()]=bgra(im)
def camera(t):
    global SHIFT
    SHIFT=-1590+3260*(.31*t/10+.69*smooth(.1,10,t))
    Z=31.4-2.72*t-.027*t*t
    off=21-95*smooth(.39,6.35,t)+55*smooth(7.26,10.3,t)
    return Z,off
def scene(t,z):
    img(sky_tex,-130+SHIFT/222,-80)
    img(cloud_tex,-150+SHIFT/249-t*3.37,-80)
    with tr(SHIFT/222,0):
        glints(t)
        for i,(dx,dy,k) in enumerate([(0,0,.95),(-76,33,.66),(-129,15,.54)]):
            gull(t,67+56*t+dx,258+19*sin(t*.71)+dy-11*t,k,i*2)
    img(village_tex,-210+SHIFT/61,0)
    with clip([(0,baseY(0,-2.783)),(1200,baseY(1200,-2.783)),(1200,1390),(0,1390)]):draw_road(t,z)
    polework()
    c.save();c.concat(groundmatrix(SHIFT));img(farwall,-216,265,1630,669);c.restore()
    draw_train(z,t)
def render(idx):
    t=idx/30
    z,off=camera(t)
    s=surface(1200,1200)
    with painton(s,y=off):
        c.clear(value('2a4854'))
        scene(t,z)
        if t<1.54:
            # A short focus pull from foreground petals to the approaching car
            rad=(1-smooth(.15,1.54,t))*4.25*S
            if rad>.21:
                bg=bgra(s.makeImageSnapshot())
                sm=cv2.GaussianBlur(bg,(0,0),rad)
                c.save();c.resetMatrix();c.drawImage(asimg(sm),0,0);c.restore()
        bush_frame(t,z)
        branchframe(t)
        beams(t)
    frame=bgra(s.makeImageSnapshot())
    if S!=1:frame=cv2.resize(frame,(1200,1200),interpolation=cv2.INTER_AREA)
    return gradeframe(frame)
def movie():
    from pathlib import Path
    out=Path('frames')
    out.mkdir(exist_ok=True)
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1200x1200','-framerate','30','-i','-','-an','-c:v','libx264','-preset','slow','-threads','2','-crf','15','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-g','60','-movflags','+faststart','film.mp4']
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as ff:
        for i in range(300):
            frame=render(i)
            if i in (0,45,91,122,145,161,184,229,268,299):
                cv2.imwrite(str(out/('f%03d.png'%i)),frame)
            ff.stdin.write(frame.tobytes())
            if i%15==0:report('Rendering %03d/300'%(i+1))
        ff.stdin.close()
        if ff.wait()!=0:raise RuntimeError('ffmpeg failed')
    report('300 frames, 30 fps')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--scale',type=float,default=2.)
    ap.add_argument('--film',action='store_true')
    ap.add_argument('--stills',type=int,nargs='+',default=[0,90,140,170,240,292])
    args=ap.parse_args()
    S=args.scale
    init()
    if args.film:
        movie()
        raise SystemExit
    for i in args.stills:
        frame=render(i)
        cv2.imwrite('frame%03d.png'%i,frame)
        report('Frame',i)
