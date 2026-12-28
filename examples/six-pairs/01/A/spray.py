"""Ballistic sprindrift from the skin and the changing waterline."""
from util import *
from whale import Skeleton,make_body,make_fin,make_fluke
from sky import points,flare
from galaxy import galaxy_view

@njit(cache=True)
def spray_field(canvas,x,y,vx,vy,r,lum):
    h,w=canvas.shape[:2]
    for i in range(len(x)):
        X=x[i];Y=y[i]
        if lum[i]<.01 or X<-20 or X>w+20 or Y<-20 or Y>h+20:continue
        dx=vx[i]*.014;dy=vy[i]*.014
        rad=r[i];m=min(7,1+int(math.sqrt(dx*dx+dy*dy)/rad*1.5))
        for j in range(m):
            xx=X+dx*((j+.5)/m-.5); yy=Y+dy*((j+.5)/m-.5)
            for b in range(max(0,int(yy-rad)),min(h,int(yy+rad+1))):
                v=((b-yy)/rad)**2
                for a in range(max(0,int(xx-rad)),min(w,int(xx+rad+1))):
                    q=1.-((a-xx)/rad)**2-v
                    if q>0.:canvas[b,a]+=q*q*lum[i]/m

@njit(cache=True)
def water_shade(scene,field,fog,light):
    h,w=field.shape
    for j in range(h):
        for i in range(w):
            density=field[j,i]; f=fog[j,i]
            if density+f<.002:continue
            p=light[j,i]
            u=1.-math.exp(-density*.93)
            v=1.-math.exp(-f*.36)
            foam=.67+.333*math.tanh((p*.59+(density-f)*.33)/(.42+f*.79)-.44+1.57/(density+.98))
            scattering=1.-math.exp(-density*.33)
            a=(1.-u)*(1.-v)
            b=(1.-u)*v
            scene[j,i,0]=scene[j,i,0]*a+47.*b+u*(12.+foam*194.+scattering*34.)
            scene[j,i,1]=scene[j,i,1]*a+176.*b+u*(70.+foam*186.+scattering*23.)
            scene[j,i,2]=scene[j,i,2]*a+209.*b+u*(114.+foam*152.+scattering*18.)

def surface_track(t,late):
    if late:
        return (curve(t,(4.43,920),(4.61,912),(4.98,873),(5.4,851),(5.81,762),(6.05,725),(6.38,709)),
                curve(t,(4.42,6),(4.6,61),(4.99,120),(5.45,101),(5.84,47),(6.09,95),(6.5,31)))
    return (curve(t,(.68,505),(1.1,492),(1.4,472),(1.8,415),(2.13,351),(2.83,327),(3.2,267)),
            curve(t,(.68,27),(1.16,48),(1.44,129),(1.8,119),(2.1,60),(2.46,26),(2.8,131),(3.2,55)))

def cast_rings(q,n,m,late=False,foam=False):
    def rand(low,high):return q.uniform(low,high,(n,1))
    def noise():return q.standard_normal((n,m))
    t=rand(4.49,6.32) if late else rand(.88,2.94)
    if foam:t=t+rand(-.13,.33)
    cx,rad=surface_track(t,late)
    a=rand(0,tau)
    r=rad*rand(.85,1.19)
    attenuation=ss(.68,1.31,t) if not late else ss(4.39,4.68,t)
    energy=rand(.6,1.23)*attenuation
    # Group velocities into ragged sheets and narrow crest jets.
    speed=(146.+89.*np.sin(a*7.0+t*4)+rand(23.,114.))*energy
    up=(315.+112.*np.cos(a*9.-t*8)+rand(-23.,114.))*energy
    if late:up*=1.17
    if foam:up*=.29;speed*=.47
    stretch=q.random((n,m))
    start=t+.061*noise()+.112*stretch
    xx=cx+np.cos(a)*r+noise()*7
    zz=np.sin(a)*r+noise()*11
    yy=zz*.13+noise()*5.
    vx=np.cos(a)*speed*(1.-.36*stretch)+noise()*13.
    vy=-up*(1.-.64*stretch)+noise()*15.
    vz=np.sin(a)*speed*(1.-.55*stretch)+noise()*11.
    r=1.02+q.power(.42,(n,m))*2.41
    if foam:r*=1.32
    lum=q.uniform(.21,1.61,(n,m))
    if foam:lum*=.73
    return np.column_stack([arr.ravel() for arr in [start,xx,yy,zz,vx,vy,vz,r,lum]]).astype('f4')

def sheets(q,late):
    # Short-lived coherent jets are fed by the accelerating displacement front.
    n=149;m=31;o=16
    rnd=lambda a,b:q.uniform(a,b,(n,1,1))
    jitter=lambda:q.standard_normal((n,m,o))
    ang=rnd(0.,tau)
    start=rnd(4.51,5.89) if late else rnd(1.06,2.57)
    start=start+np.linspace(0,1,m)[None,:,None]*rnd(.12,.45)+jitter()*.009
    center,r0=surface_track(start,late)
    diameter=np.linspace(-.5,.5,o)[None,None,:]
    a=ang+diameter*rnd(.08,.19)+jitter()*.011
    radius=r0+rnd(-8.,11.)+jitter()*3.5
    peak=rnd(290.,543.)*ss(.87,1.43,start)
    if late:peak*=1.09
    d=diameter+0.*start
    stride=np.linspace(0,1,m)[None,:,None]
    x=center+np.cos(a)*radius
    z=np.sin(a)*radius
    y=z*.14+jitter()*3.1
    fly=rnd(143.,348.)*(1.+.13*d)*(1.-.17*stride)+jitter()*3.
    vx=fly*np.cos(a)
    vz=fly*np.sin(a)
    vy=-(1.-.29*stride-.24*d*d)*peak+jitter()*6.
    r=1.01+q.power(.61,start.shape)*1.27
    power=rnd(.47,1.27)*q.uniform(.27,1.27,start.shape)
    return np.column_stack([v.ravel() for v in (start,x,y,z,vx,vy,vz,r,power)]).astype('f4')

def bow(q):
    n=16300
    t=q.uniform(.963,1.635,n)
    cx,r=surface_track(t,False)
    angle=q.uniform(0.,np.pi,n)
    x=cx+np.cos(angle)*r+q.normal(0.,7.,n)
    z=128.+np.sin(angle)*93.+q.normal(0.,19.,n)
    y=.137*z+q.normal(0.,6.,n)
    vx=np.cos(angle)*q.uniform(78,211,n)
    vy=-q.uniform(65.,253.,n)*ss(.912,1.35,t)
    vz=q.uniform(0.,73.,n)
    w=q.uniform(1.18,3.42,n)
    a=q.uniform(.26,1.31,n)
    return np.column_stack([t,x,y,z,vx,vy,vz,w,a]).astype('f4')

def skin_drips(q):
    # Emitters are fixed to the moving mesh, including both flippers and flukes.
    body=make_body(137,104)[0]
    fin=make_fin(1,74,13)[0]
    tail=make_fluke(1,121,22)[0]
    result=[]
    for t in np.arange(1.15,5.91,.037):
        a=Skeleton(t);b=Skeleton(t-.019)
        def sample(sk):
            p=sk.project(sk.bend(body))
            near=sk.project(sk.extend(fin,1))
            far=sk.project(sk.extend(fin,-1))
            back=sk.project(sk.bend(tail))
            reverse=sk.project(sk.bend(tail*[1,1,-1]))
            return np.vstack([d.reshape(-1,3) for d in (p[:,7:55],near,far,back,reverse)])
        start=sample(a);old=sample(b)
        vis=(start[:,1]<tide(t)-3.)&(start[:,1]>0.)
        ids=np.flatnonzero(vis)
        if not len(ids):continue
        # More water leaves the whale on the way out than on the way down
        n=int(71*ss(5.99,2.49,t)+10)
        ids=q.choice(ids,n,replace=True)
        mm=8
        idx=np.repeat(ids,mm)
        v=(start[idx]-old[idx])/.019
        v[:,1]-=(horizon(t)-horizon(t-.019))/.019
        v[:,0]-=(pan(t)-pan(t-.019))/.019
        k=len(idx)
        vv=v*np.repeat(q.uniform(.23,.66,(n,1)),mm,axis=0)+q.standard_normal((k,3))*7.
        vv[:,1]+=q.uniform(8,58,k)
        p=start[idx]+q.standard_normal((k,3))*2.
        p[:,0]-=pan(t)
        p[:,1]-=tide(t)
        z=1.04+q.power(.39,k)*1.58
        lum=q.uniform(.14,1.14,k)
        result.append(np.column_stack([t+q.random(k)*.033,p,vv,z,lum]))
    return np.vstack(result).astype('f4')

class Waterfall:
    def __init__(self):
        q=rng(379)
        self.parts=np.vstack([cast_rings(q,715,36),cast_rings(q,954,38,True),cast_rings(q,599,60,False,True),cast_rings(q,633,68,True,True),skin_drips(q),sheets(q,False),sheets(q,True),bow(q)])
        self.parts=self.parts[self.parts[:,0].argsort()]
    def sample(self,t):
        a,b=np.searchsorted(self.parts[:,0],[t-2.75,t])
        start,x,y,z,vx,vy,vz,r,k=self.parts[a:b].T
        age=t-start
        X=x+vx*age+pan(t)
        Y=y+vy*age+201.*age**2+tide(t)
        Z=z+vz*age
        surf=tide(t)+.14*Z
        lum=k*ss(-.017,.085,age)*ss(2.68,1.06,age)*ss(surf+21.,surf-1.,Y)
        return X,Y,Z,vx,vy+402.*age,r,lum
    def render(self,im,data,front,depth):
        X,Y,Z,vx,vy,r,k=data
        sel=(k>.015)&(X>-8)&(Y>-9)&(X<1208)&(Y<1208)
        if depth is not None:
            x,y,pic,alpha,z=depth
            ix=(X-x).astype('i4');iy=(Y-y).astype('i4')
            inside=(ix>=0)&(ix<z.shape[1])&(iy>=0)&(iy<z.shape[0])
            near=(Z>28.)
            near[inside]=Z[inside]>z[iy[inside],ix[inside]]+1.5
            sel&=near if front else ~near
        elif front:return
        if not np.any(sel):return
        X,Y,vx,vy,r,k=[np.ascontiguousarray(a[sel],dtype='f4') for a in (X,Y,vx,vy,r,k)]
        low=max(0,int(Y.min())-36);hi=min(1200,int(Y.max())+38)
        field=np.zeros((hi-low,1200),np.float32)
        spray_field(field,X,Y-low,vx,vy,r,k)
        fog=glow(field,4.7)
        light=cv2.Sobel(fog,cv2.CV_32F,0,1,ksize=3)
        light+=cv2.Sobel(field,cv2.CV_32F,0,1,ksize=3)*.143
        water_shade(im[low:hi],field,fog,light)

if __name__=='__main__':
    import time
    a=time.time();sp=Waterfall();print('emit',time.time()-a)
    for t in [1.85,3.46,5.3,6.01]:
        a=time.time()
        im=np.zeros((1200,1200,3),np.float32)+np.array([24,43,80],dtype='f4')
        sp.render(im,sp.sample(t),False,None)
        save('spray%.2f.png'%t,im)
        print(t,time.time()-a)
