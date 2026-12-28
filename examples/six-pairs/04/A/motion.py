"""Staging, collision, piece tumbling, assembly, butterfly anatomy, wingbeats and camera."""
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.interpolate import CubicSpline, PchipInterpolator
from numba import njit
import math
import ceramic
import paint
from math import sin,cos,pi
HIT=58.
PIVOT=np.array([0.,156.,0.])
def unit(x):return x/max(1e-12,np.linalg.norm(x))
def sat(x):return np.clip(x,0,1)
def ease(t):
    t=sat(t);return t*t*(3-2*t)
def ramp(a,b,t):return ease((t-a)/(b-a))
def keys(points,shape=False):
    a=np.array(points,float)
    return (PchipInterpolator if shape else CubicSpline)(a[:,0],a[:,1:],axis=0)
def rot(a,b,c):return Rotation.from_euler('xyz',[a,b,c],degrees=True).as_matrix()
def Ry(angles):return Rotation.from_euler('y',angles,degrees=True).as_matrix()
def cup(f):
    u=f/HIT
    drop=max(0,(f-20)/38)
    q=drop**2.25
    R=rot(14+5*sin(u*pi)-8*q,-16+29*u,11-9*u-19*q)
    c=np.array([-50+28*u+2*sin(2*u),695+16*sin(pi*u)-515*q,8+64*sin(pi*u)-3*q])
    return c,R
flight=keys([
    [74,0,350,-54,16,3,0],
    [112,-8,368,-24,20,-6,-4],
    [143,-19,433,-21,14,-11,-5],
    [166,-25,446,-12,14,-7,4],
    [182,0,462,36,19,3,2],
    [192,21,426,51,24,11,-1],
    [201,41,471,71,19,22,-10],
    [214,75,525,88,4,16,-11],
    [224,67,477,63,13,-12,8],
    [235,-6,502,21,30,-29,16],
    [245,-56,551,-43,34,-21,12],
    [254,-72,505,-14,23,-8,1],
    [263,-60,535,61,8,21,-14],
    [271,17,569,105,16,27,-11],
    [282,51,522,102,21,9,-4],
    [294,14,526,89,17,-5,4],
    [305,-25,556,102,15,-10,8],
])
beats=keys([[72,60],[109,53],[137,46],[158,37],[172,19],[182,3],[190,-12],
            [199,64],[211,-22],[221,55],[232,-29],[243,69],[253,-14],[263,61],[275,-28],
            [284,41],[295,-4],[304,9]],True)
def body(f):
    f=max(74.,f)
    t=flight(f)
    return t[:3],rot(*(t[3:]-[25,0,0]))
def wing(f):
    t=max(74.,f)
    a=float(beats(t)[0])
    lag=float(beats(t-2)[0])-a
    return np.array([a,a-2.0+3.1*math.tanh(lag*.117)])
def camera(f):
    track=ramp(15,72,f)
    up=ramp(93,179,f)
    pitch=19.5-4.8*track+.1*up+.6*sin(f*.042)
    target=589-345*track+206*up+62*ramp(186,256,f)
    focal=2975+162*(1-ramp(0,48,f))+125*ramp(0,49,f)-274*ramp(59,95,f)+155*up+85*ramp(222,299,f)
    zdist=2975
    c=cos(pitch*pi/180);s=sin(pitch*pi/180)
    C=np.array([0.,target+s*zdist,c*zdist])
    R=np.array([[1,0,0],[0,c,-s],[0,s,c]])
    return C,R,focal
def project(p,cam):
    C,R,z=cam
    q=(p-C)@R.T
    return 600+q[...,:2]*[-z,z]/q[...,2:]
def craft():
    """Stack circular sections, using the derivative of the radius for surface normals."""
    verts=[];fac=[];idx=0
    def tube(curve,radius,mat,n=10,ratio=1):
        nonlocal idx
        curve=np.asarray(curve,float)
        r=np.broadcast_to(np.asarray(radius,float),(len(curve),))
        dy=ceramic.normalize(np.gradient(curve,axis=0))
        z=np.tile([0.,0.,1.],(len(curve),1))
        a=ceramic.normalize(np.cross(dy,z))
        b=np.cross(a,dy)
        th=np.arange(n)*2*pi/n
        spl=a[:,None]*np.cos(th)[None,:,None]+b[:,None]*np.sin(th)[None,:,None]*ratio
        p=curve[:,None]+r[:,None,None]*spl
        ns=ceramic.normalize(np.cross(np.roll(p,-1,axis=1)-np.roll(p,1,axis=1),np.gradient(p,axis=0)))
        ns=ns*np.sign((ns*spl).sum(-1,keepdims=True))
        v=np.zeros((len(p)*n,16),'f')
        v[:,:3]=p.reshape(-1,3)
        v[:,3:6]=ns.reshape(-1,3)
        v[:,12]=mat;v[:,13]=0
        verts.append(v)
        i=np.arange(len(curve)-1)[:,None]*n+np.arange(n)[None,:]+idx
        j=np.arange(len(curve)-1)[:,None]*n+np.roll(np.arange(n),-1)[None,:]+idx
        fac.append(np.stack([i,j,i+n,i+n,j,j+n],axis=-1).reshape(-1,3))
        idx+=len(v)
    def bead(p,size,mat,n=12):
        r,y,z=size
        u=np.linspace(-pi/2+.002,pi/2-.002,n)
        points=np.tile(np.array(p,float),(n,1));points[:,1]+=y*np.sin(u)
        tube(points,r*np.cos(u),mat,n*2,z/r)
    def path(points,radius,mat,step=3):
        c=paint.smooth_path(points,step)
        tube(c,np.interp(np.linspace(0,1,len(c)),np.linspace(0,1,len(radius)),radius),mat)
    # dark abdomen emerging from a set of overlapping gold-edged porcelain scales
    for j in range(9):
        p=[0,-31-12*j,21-j*.7]
        w=12.8-.89*j
        bead([0,p[1]-4,p[2]],(w+.1,9.3,w*.86),7,8)
        bead(p,(w+.2,11,w*.91),8,9)
        bead([0,p[1]+.4,p[2]+w*.86],(max(.9,3.3-.25*j),3.7,1.2),10,6)
    bead((0,5,23),(19,39,17),7,15)
    bead((0,6,24),(18.3,37,17.7),8,14)
    bead((0,10,41),(5.3,25,2),7)
    bead((0,12,43),(2.3,18,2.4),10)
    bead((0,46,21),(14,16,12),7)
    bead((0,48,24),(13.7,14.6,13.3),8)
    for s in [-1,1]:
        bead((s*10.4,49,30),(7,9.8,6),7,10)
        bead((s*11.5,50,31.6),(6.1,8.5,5.7),9,11)
        path([(s*5,58,23),(s*14,84,19),(s*32,109,18),(s*58,141,11),(s*72,173,8),(s*74,194,14)],
             [2.3,1.66,1.01,.81,1.62],7)
        path([(s*73.1,182,10),(s*74.3,192,13),(s*75.3,201,15)],[1.2,3.06,.4],7)
        bead((s*75,197,15),(2.3,4,2.3),10,6)
        for k in range(3):
            a=29-15*k
            path([(s*9,a,25),(s*22,a+2,29),(s*(36+5*k),a+18-k*19,21),(s*(40+k*9),a+31-34*k,16)],
                 [2.7,2,1.26,.38],7)
    return np.vstack(verts),np.vstack(fac).astype('i')
@njit(cache=True,fastmath=True)
def position(verts,offsets,origin,rots,target,change,heat,bend,kinds):
    out=np.empty((len(verts),16),np.float32)
    for j in range(len(origin)):
        R=rots[j]
        tx=target[j,0];ty=target[j,1]
        t=change[j]
        side=kinds[j,1];kind=kinds[j,0];b=bend[kind]
        ylo=10000.
        for i in range(offsets[j],offsets[j+1]):
            v=verts[i]
            # differential lag at the wingtips after the last joins lock
            x=v[6]; y=v[7]
            z=v[8]
            nx=v[9];ny=v[10];nz=v[11]
            if abs(b)>1e-5:
                a=side*b*(abs(x)*.00235+y*.0006)
                sa=math.sin(a);ca=math.cos(a)
                dx=x-side*9
                x=side*9+dx*ca-z*sa
                z=z*ca+dx*sa
                na=2*a
                c=math.cos(na);s=math.sin(na)
                nx,nz=nx*c-nz*s,nz*c+nx*s
            xx=(x-tx)*t+v[0]*(1-t)
            yy=(y-ty)*t+v[1]*(1-t)
            zz=z*t+v[2]*(1-t)
            nx=nx*t+v[3]*(1-t)
            ny=ny*t+v[4]*(1-t)
            nz=nz*t+v[5]*(1-t)
            for d in range(3):
                out[i,d]=origin[j,d]+R[d,0]*xx+R[d,1]*yy+R[d,2]*zz
                out[i,3+d]=R[d,0]*nx+R[d,1]*ny+R[d,2]*nz
            for k in range(8):out[i,k+6]=v[12+k]
            out[i,14]=t
            out[i,15]=heat[j]
            if out[i,1]<ylo:ylo=out[i,1]
        if ylo<.15:
            for i in range(offsets[j],offsets[j+1]):out[i,1]+=.15-ylo
    return out
class Stage:
    def __init__(self):
        mesh=ceramic.mesh()
        self.__dict__.update(mesh)
        self.bv,self.bf=craft()
        self.iv,self.it=ceramic.intact()
        self.both=np.vstack([self.faces,self.bf+len(self.verts)]).astype('i')
        rng=np.random.default_rng(3425)
        n=len(self.sp)
        C,R=cup(HIT)
        self.w0=(self.sp-PIVOT)@R.T+C
        self.r0=R@self.sr
        X,Y,Z=self.w0.T
        rnd=lambda a,b:rng.uniform(a,b,n)
        self.delay=rnd(0,1.7)+Y*.009
        self.vel=np.column_stack([X*.038+rnd(-8,8),rnd(6.5,23)-Y*.034,Z*.036+rnd(-6,7)])
        self.vel[:,0]-=1.55
        self.vel[:,0]=np.clip(self.vel[:,0],(-518-X)/17.9,(518-X)/17.9)
        self.vel[:,2]=np.clip(self.vel[:,2],(-538-Z)/17.9,(455-Z)/17.9)
        self.spin=ceramic.normalize(rng.normal(size=(n,3)))*rnd(.048,.247)[:,None]
        self.height=rnd(9,23)
        self.weight=rnd(.72,1.12)
        self.elastic=rnd(.18,.47)
        rad=np.abs(self.tp[:,0])/420
        self.start=81+rnd(0,18)+rad*9-self.tp[:,1]*.023
        self.lock=139+rnd(0,16)+rad*24-self.tp[:,1]*.012
        self.lock=np.clip(self.lock,141,180)
        self.twist=rnd(.78,1.83)
        self.arc=rnd(72,259)
        self.flutter=rnd(-45,45)
        self.axis=ceramic.normalize(rng.normal(size=(n,3)))
        self.roll=rnd(-3.2,3.2)
        self.upright=rnd(.47,.67)
        self.m0,self.mr=self.bounce(self.start)
    def bounce(self,f):
        t=np.maximum(0.,f-HIT-self.delay)
        v=self.vel[:,1];h=self.height
        a=self.weight
        y0=self.w0[:,1]-np.minimum(self.delay,np.maximum(0,f-HIT))*8
        tm=(v+np.sqrt(np.maximum(0,v*v+2*a*(y0-h))))/a
        y=y0+v*t-.5*a*t*t
        up=(a*tm-v)*self.elastic
        y=np.where(t>tm,h+np.maximum(0.,(t-tm)*(up-.5*a*(t-tm))),y)
        d=19*(1-np.exp(-t/19))
        pos=self.w0+d[:,None]*self.vel
        pos[:,1]=y
        r=Rotation.from_rotvec(self.spin*(27*(1-np.exp(-t/27)))[:,None]).as_matrix()@self.r0
        return pos,r
    def pose(self,f):
        n=len(self.sp)
        zero=np.zeros(n)
        if f<=HIT:
            c,r=cup(f)
            heat=ramp(HIT-1,HIT+.6,f)*np.exp(-self.sp[:,1]/163.)
            return c+(self.sp-PIVOT)@r.T,r@self.sr,zero,heat
        if f<self.start.max()+1:
            pos,rr=self.bounce(np.minimum(f,self.start))
        else:pos,rr=self.m0,self.mr
        crack=np.exp(-((f-HIT-self.delay-1)/2.9)**2)
        if f<self.start.min():return pos,rr,zero,crack
        root,R=body(f)
        kind=self.kinds[:,0];side=self.kinds[:,1]
        wf=wing(f)
        turn=Ry(-wf[kind]*side)
        RT=R@turn
        cent=np.column_stack([self.tp,zero])
        pivot=np.column_stack([side*9,zero,zero])
        target=root+pivot@R.T+np.einsum('ijk,ik->ij',RT,cent-pivot)
        k=sat((f-self.start)/(self.lock-self.start))
        s=ease(k)
        # The two gusts rotate as they rise. Each shard follows a ballistic path
        # until captured by its own gust, with zero speed at the final attachment.
        P=(1-s[:,None])*pos+s[:,None]*target
        sine=np.sin(k*pi)**2
        swirl=self.twist*sine*(.75+.4*(1-k))
        x,z=P[:,0],P[:,2]
        qx=x*np.cos(swirl)-z*np.sin(swirl)
        qz=z*np.cos(swirl)+x*np.sin(swirl)
        P[:,0]=qx*(1-.4*sine)+sine*(side*182+self.flutter)
        P[:,2]=qz*.99+sine*(165*side+self.flutter*2)+.01*z
        P[:,1]+=self.arc*sine
        # Freeze the destination spin axis before the shortest arc can change sign.
        if not hasattr(self,'locked'):
            seq=flight(self.lock)
            endR=Rotation.from_euler('xyz',seq[:,3:]-[25,0,0],degrees=True).as_matrix()
            endW=np.array([wing(z)[i] for z,i in zip(self.lock,kind)])
            endR=endR@Ry(-endW*side)
            self.locked=Rotation.from_matrix(endR@np.transpose(self.mr,(0,2,1))).as_rotvec()
            self.fixed=endR
        progress=ramp(0,.93,k)
        mat=Rotation.from_rotvec(self.locked*progress[:,None]).as_matrix()@rr
        extra=Rotation.from_matrix(RT@np.transpose(self.fixed,(0,2,1))).as_rotvec()
        mat=Rotation.from_rotvec(extra*progress[:,None]).as_matrix()@mat
        mat=Rotation.from_rotvec(self.axis*(sine*self.roll)[:,None]).as_matrix()@mat
        glaze=ramp(self.upright,.963,k)
        heat=crack+np.exp(-((f-self.lock+1.5)/5.1)**2)
        return P,mat,glaze,heat
    def geometry(self,f):
        pose=self.pose(f)
        if f<HIT-.7:
            c,r=cup(f)
            iv=self.iv.copy()
            iv[:,:3]=(iv[:,:3]-PIVOT)@r.T+c
            iv[:,3:6]=iv[:,3:6]@r.T
            return iv,self.it,pose
        lag=ramp(180,190,f)
        bend=lag*(wing(f-2.1)-wing(f))*.0136
        bend[1]=bend[0]*.97
        v=position(self.verts,self.breaks,*pose[:2],self.tp,*pose[2:],bend,self.kinds)
        if f<117:return v,self.faces,pose
        p,r=body(f)
        q=ramp(117,151,f)
        bv=self.bv.copy()
        flex=(.057*sin(.18*f)+.075*sin(.31*f))
        sway=ramp(60,205,bv[:,1])
        bv[:,0]*=(1+flex*sway)
        bv[:,2]+=sway*14.2*sin(.163*f)
        bv[:,2]+=ramp(-29,-136,bv[:,1])*13*sin(.21*f)
        bv[:,:3]=(bv[:,:3]*q)@r.T+p
        bv[:,3:6]=bv[:,3:6]@r.T
        bv[:,15]=math.exp(-((f-138)/9)**2)
        return np.vstack([v,bv]),self.both,pose
if __name__=='__main__':
    t=Stage()
    for f in [0,18,40,47,55,58,62,67,76,87,108,123,136,166,178,195,210,230,246,260,280,299]:
        v,tri,pose=t.geometry(f)
        a=project(v[:,:3],camera(f))
        print(f,a.min(0).astype(int),a.max(0).astype(int),v[:,1].min())
