"""Depth-aware airborne glaze dust, selected specular glints, and particle trajectories."""
from math import sin,cos,sqrt,pi,exp
import math
import numpy as np
import cv2
from numba import njit
from motion import camera,project,body,cup,wing,ramp,rot,HIT,PIVOT
import paint, ceramic
from optics import sat,sm
WARM=np.array([1.,.69,.285])
COOL=np.array([.51,.89,1.])
WHITE=np.array([1.,.92,.72])
def point(p,cam):
    c,r,f=cam
    q=(np.asarray(p)-c)@r.T
    q[...,:2]=600+q[...,:2]*[-f,f]/q[...,2:]
    q[...,2]=-3100/q[...,2]
    return q
@njit(cache=True,fastmath=True)
def splashes(img,depth,p,q,colors,width,kind):
    for i in range(len(p)):
        if colors[i,0]<.04:continue
        sx=p[i,0];sy=p[i,1];sz=p[i,2]
        ex=q[i,0];ey=q[i,1];ez=q[i,2]
        w=max(.4,width[i])
        h=w*(1.19 if kind==1 else 2.48)
        x0=max(0,int(min(sx,ex)-h));x1=min(1200,int(max(sx,ex)+h+1))
        y0=max(0,int(min(sy,ey)-h));y1=min(1200,int(max(sy,ey)+h+1))
        if x1<=x0 or y1<=y0:continue
        dx=ex-sx;dy=ey-sy
        k=1./(dx*dx+dy*dy+1.e-7)
        for y in range(y0,y1):
            for x in range(x0,x1):
                t=sat(((x-sx)*dx+(y-sy)*dy)*k)
                if depth[y,x]>sz+(ez-sz)*t+.0014:continue
                u=x-sx-t*dx;v=y-sy-t*dy
                rr=(u*u+v*v)/(w*w)
                if kind==1:
                    a=sm((1.03-rr)*1.48)+.43*sm((.39-abs(rr-.77))*2.23)
                else:
                    a=math.exp(-rr)
                    if kind==2:a*=.35+.65*t
                for c in range(3):img[y,x,c]+=colors[i,c]*a
@njit(cache=True,fastmath=True)
def flare(img,sx,sy,sc,brightness,c,theta):
    if brightness<.012:return
    r=int(62*sc)+1
    u,v=math.sin(theta),math.cos(theta)
    for y in range(max(0,int(sy)-r),min(1200,int(sy)+r)):
        for x in range(max(0,int(sx)-r),min(1200,int(sx)+r)):
            a=((x-sx)*v+(y-sy)*u)/sc
            b=(-(x-sx)*u+(y-sy)*v)/sc
            rr=a*a+b*b
            direct=math.exp(-rr*.097)
            gl=1./(1.+rr*.031)
            streak=math.exp(-abs(a)*.086-b*b*.61)+.74*math.exp(-abs(b)*.104-a*a*.67)
            extra=math.exp(-abs(a+b)*.16-(a-b)**2*.59)+math.exp(-abs(b-a)*.16-(a+b)**2*.59)
            bright=brightness*(direct*405+gl*93+streak*278+extra*105)
            img[y,x,0]+=bright*c[0]
            img[y,x,1]+=bright*c[1]
            img[y,x,2]+=bright*c[2]
def wingpoint(f,x,y,kind,z0=None):
    w=wing(f)
    s=1 if x>=0 else -1
    a=pi*w[kind]/180
    b=(wing(f-2.1)[0]-w[0])*.0136*ramp(180,190,f)*(.97 if kind else 1.)
    a+=b*(abs(x)*.00235+y*.0006)
    z=(0 if kind else 19)+4*sin(x*.029+s*y*.013)+2.5*cos(x*.018-s*y*.025)-(x*x*.00011+y*y*.000055)
    if z0 is not None:z=z0
    X=x-s*9
    v=[s*9+X*cos(a)-s*z*sin(a),y,z*cos(a)+s*X*sin(a)]
    c,r=body(f)
    return c+r@v
def cup_point(f,angle):
    c,r=cup(f)
    return c+(np.array([262*sin(angle),332,262*cos(angle)])-PIVOT)@r.T
def star(rgb,z,v,scale,alpha,col,f):
    x,y,d=v
    if alpha<=.015 or not(1<x<1198 and 1<y<1198):return
    if z[int(y),int(x)]>d+.021:return
    flare(rgb,x,y,scale,alpha,col,.21+.153*sin(.034*f))
def colors(rng,n,moist=.28):
    c=rng.uniform(0,1,n)
    return np.where((c<moist)[:,None],COOL,np.where((c>.86)[:,None],WHITE,WARM))
class Dust:
    def __init__(self,stage):
        rng=np.random.default_rng(517)
        rnd=rng.uniform
        # slowly drifting pollen and otherwise defocused sources of light
        n=585
        self.drift=rng.uniform(-1,1,(n,10))
        self.driftc=colors(rng,n,.44)
        self.disc=[]
        for x,y,w in [(138,216,169),(976,738,179),(996,126,181),(117,988,176),(620,1056,307)]:
            for i in range(17):
                self.disc.append([rng.normal(x,w),rng.normal(y,w),rnd(2,17),rnd(0,6),rnd(.7,2.1),rnd(2,29)])
        self.disc=np.array(self.disc)
        self.discc=colors(rng,len(self.disc),.41)
        # impact ejecta
        n=713
        self.birth=HIT-.06+rnd(0.,8.56,n)**1.04
        self.life=rnd(16,71,n)
        phi=rnd(0,2*pi,n)
        speed=rnd(2,29,n)
        radius=rnd(12,137,n)
        self.p0=np.column_stack([radius*np.sin(phi)+22,rnd(1,48,n),radius*np.cos(phi)-14])
        self.v=np.column_stack([speed*np.sin(phi),rnd(5,32,n),speed*np.cos(phi)])
        self.grav=rnd(.65,1.27,n)
        self.spark=rnd(.3,1.,n)
        self.sparkc=colors(rng,n,.26)
        self.sparkW=.51+rnd(0,1,n)**2*1.25
        # Trajectories of the real porcelain fragments, sampled for persistent trails.
        self.path=np.array([stage.pose(f)[0] for f in range(52,190)])
        self.track=rng.choice(172,24,replace=False)
        self.trackc=colors(rng,24,.38)
        self.trackwidth=rnd(.43,.91,24)
        n=1040
        self.liftoff=rng.integers(77,170,n)
        self.lifetime=rnd(11,43,n)
        j=rng.integers(0,172,n)
        self.orig=self.path[self.liftoff-52,j]+rng.normal(0,13,(n,3))
        self.dirn=.096*(self.path[self.liftoff-52,j]-self.path[self.liftoff-53,j])+rng.normal([0,1.3,0],[1.44,1.05,1.52],(n,3))
        self.spinc=colors(rng,n,.30)
        self.spinW=rnd(.56,1.83,n)
        self.spinbr=rnd(106,465,n)
        self.phase=rnd(0,2*pi,n)
        # enamel scale dust shed from the moving wing tips, seeded directly in world space
        n=820
        self.arrive=rng.integers(166,300,n)
        self.dur=rnd(18,60,n)
        self.wingc=colors(rng,n,.48)
        self.wingW=rnd(.46,1.76,n)
        self.wingshine=rnd(64,359,n)
        self.wingP=[]
        self.wingD=[]
        shapes=[paint.outline(0),paint.outline(1)]
        for i,t in enumerate(self.arrive):
            k=rng.integers(0,2)
            q=shapes[k]
            x,y=q[rng.integers(0,len(q))]
            x*=rng.choice([1,-1])
            p=wingpoint(t,x,y,k)
            vel=p-wingpoint(t-1,x,y,k)
            self.wingP.append(p+rng.normal(0,4,3))
            self.wingD.append(.092*vel+rng.normal([np.sign(x)*1.5,-1.1,-.4],[1.22,1.9,1.66]))
        self.wingP=np.array(self.wingP)
        self.wingD=np.array(self.wingD)
        self.wisps=rng.normal(size=(470,6))
    def ambient(self,rgb,depth,f,cam):
        sh=(project(np.array([0.,0.,0.]),cam)[1]-970)
        x,y,w,p,v,a=self.disc.T
        k=np.column_stack([x+35*np.sin(v*f*.008+p),y+sh*.32+22*np.cos(v*f*.011+p),p*0+.36])
        strength=a*(.6+.4*np.cos(v*.034*f+p))
        splashes(rgb,depth,k,k,self.discc*strength[:,None],w,1)
        x,y,z,T,rate,life,p,q,r,d=self.drift.T
        depthv=.98+.56*z
        x=600+805*x+47*np.sin(f*.021+T*5.3)+f*.25*rate
        y=677+866*y+sh*depthv*.51-f*(.47+.49*p)+52*np.cos(f*.013+q*4.)
        k=np.column_stack([x,y,depthv])
        blur=abs(z)**3
        w=.56+.41*(r+1.)+blur*5.81
        brightness=(.63+.37*np.sin(.041*f*(rate+1.5)+T*6))*(.45+.55*(d+1))
        bright=(132+44*life)*brightness/np.maximum(.93,w**1.35)
        splashes(rgb,depth,k,k,self.driftc*bright[:,None],w,0)
    def impact(self,rgb,z,f,cam):
        t=f-self.birth
        def cloud(t):
            d=(1.-np.exp(-t/28))*28.
            p=self.p0+d[:,None]*self.v
            p[:,1]=self.p0[:,1]+self.v[:,1]*t-self.grav*t*t*.5
            return p
        pos=cloud(t)
        alpha=ramp(-.1,1,t)*ramp(self.life,5,t)*ramp(-2,4,pos[:,1])
        c=self.sparkc*(alpha*485*self.spark)[:,None]
        w=self.sparkW*(.85+.3*self.spark)
        p=point(pos,cam);q=point(cloud(t-.69),cam)
        splashes(rgb,z,q,p,c,w,2)
        splashes(rgb,z,p,p,c*.085,w*3.18,0)
        for j in range(0,len(p),48):
            star(rgb,z,p[j],.55,alpha[j]*.71*self.spark[j],self.sparkc[j],f)
        a=exp(-((f-HIT-2.9)/2.6)**2)
        star(rgb,z,point([53.,7.,90.],cam),3.9,a,WARM,f)
    def stream(self,rgb,z,f,cam):
        t=f-self.liftoff
        a=ramp(-.1,2,t)*ramp(self.lifetime,6,t)
        pos=self.orig+self.dirn*t[:,None]
        pos[:,0]+=t*.4*np.sin(t*.076+self.phase)
        pos[:,1]-=.029*t*t
        col=self.spinc*(a*self.spinbr*(.77+.23*np.sin(.33*f+self.phase)))[:,None]
        p=point(pos,cam)
        splashes(rgb,z,p,p,col,self.spinW,0)
        splashes(rgb,z,p,p,col*.066,self.spinW*3.61,0)
        if not (67<=f<=184):return
        end=int(f-52)
        pts=point(self.path[end-13:end+1,self.track],cam)
        speed=np.linalg.norm(np.diff(pts[:,:,:2],axis=0),axis=2)
        k=ramp(68,74,f)*ramp(180,157,f)
        for i in range(13):
            a=((i+1)/13.)**1.9*k*ramp(1.,9.,speed[i])
            c=self.trackc*(a*201)[:,None]
            splashes(rgb,z,pts[i],pts[i+1],c,self.trackwidth,0)
        for j in range(1,len(pts[0]),4):
            v=(.45+.55*sin(f*.37+j*5))
            star(rgb,z,pts[-1,j],.62,k*v,self.trackc[j],f)
    def eddies(self,rgb,z,f,cam):
        # A pair of turbulent paths describing the rising air around the fragments.
        if f<86 or f>177:return
        for s in [-1,1]:
            h=(f-86-2*s)/71.
            def stream(u,q):
                a=6.8*u+.16*s+q
                r=422.-84*u+43*np.sin(8.*u+.8*s)
                return np.column_stack([s*r*np.cos(a),18+693*u-71*np.sin(6.4*u),s*r*.79*np.sin(a)])
            for j in [0,1]:
                u=np.linspace(h-.35-.028*j,h-.047*j,47)
                k=ramp(0,.11,u)*ramp(1.02,.79,u)*ramp(0,.18,h)*ramp(1.27,.86,h)
                t=ramp(u[0],u[-1],u)
                pts=point(stream(u,j*.079),cam)
                br=k*t**1.65*(245-147*j)
                c=br[:,None]*(WARM if j==0 else WHITE)
                splashes(rgb,z,pts[:-1],pts[1:],c[1:],.38+.48*t,0)
                splashes(rgb,z,pts[:-1],pts[1:],c[1:]*.105,2.92+1.*t,0)
                if j==0:star(rgb,z,pts[-1],.89,k[-1],WARM,f)
            a=self.wisps if s==1 else self.wisps[::-1]
            u=np.mod(a[:,0]+h*.27+1.2,1.25)-.08
            d=h-u
            k=ramp(.445,.035,d)*ramp(-.041,.037,d)*ramp(0,.08,u)*ramp(1.10,.79,u)*ramp(1.28,.92,h)
            width=.54+.48*np.abs(a[:,1])
            p=stream(u,.023*a[:,2])+a[:,3:6]*(6.+abs(d[:,None])*76)
            pts=point(p,cam)
            br=k*(235.+119*np.sin(a[:,1]*7.+f*.19))
            col=br[:,None]*WARM
            splashes(rgb,z,pts,pts,col,width,0)
            splashes(rgb,z,pts,pts,col*.081,width*3.6,0)
    def scaledust(self,rgb,z,f,cam):
        t=f-self.arrive
        a=ramp(0.,3.,t)*ramp(self.dur,5,t)
        pos=self.wingP+self.wingD*t[:,None]
        pos[:,1]-=.023*t*t
        pos[:,0]+=t*.64*np.sin(t*.084+self.wingW*12)
        col=self.wingc*(a*self.wingshine*(.7+.3*np.cos(.23*f+self.wingW*32.)))[:,None]
        p=point(pos,cam)
        splashes(rgb,z,p,p,col,self.wingW,0)
        splashes(rgb,z,p,p,col*.07,self.wingW*3.25,0)
    def glints(self,rgb,z,f,cam):
        for g,theta,radius in [(7,-.83,1.06),(24,2.85,.92),(40,.63,1.20),(52,-1.74,.76)]:
            if abs(f-g)>10:continue
            a=exp(-((f-g)/3.35)**2)
            p=cup_point(f,theta+(f-g)*.023)
            star(rgb,z,point(p,cam),radius,a,WHITE,f)
        for g,x,y,k,scale in [(157,183,-151,1,.6),(161,-247,219,0,1.2),(172,378,290,0,1.1),
                (185,-279,-146,1,.84),(196,248,241,0,1.1),(212,-413,261,0,.88),
                (228,202,-257,1,.71),(244,-175,216,0,.8),(258,214,239,0,.86),
                (272,-174,-146,1,.8),(286,-319,270,0,.8),(295,395,292,0,1.25)]:
            if abs(f-g)>9:continue
            p=wingpoint(f,x,y,k)
            a=exp(-((f-g)/2.97)**2)
            star(rgb,z,point(p,cam),scale,a,WHITE,f)
    def apply(self,rgb,z,f,cam):
        self.ambient(rgb,z,f,cam)
        if f>=HIT-1 and f<138:self.impact(rgb,z,f,cam)
        if f>=68 and f<203:self.stream(rgb,z,f,cam)
        if f>=167:self.scaledust(rgb,z,f,cam)
        self.eddies(rgb,z,f,cam)
        self.glints(rgb,z,f,cam)
