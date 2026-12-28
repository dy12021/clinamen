"""Exact data for the shell, independent fracture cells, paired wings and gilt insect.
No external meshes. All positions/normal coordinates right-handed; Y is vertical.
"""
from pathlib import Path
import math
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial import Voronoi
from scipy.optimize import linear_sum_assignment
from math import pi,tau,sqrt,ceil
import cv2, paint
L=1250
# Lathe profile. Two splines share a normalized arc parameter.
arc=np.array([(0,38),(40,38),(68,38),(99,38),(114,40),(138,49),(174,72),
              (201,101),(224,139),(238,180),(246,227),(251,270),(258,308),(266,330)],float)
v=np.r_[0,np.cumsum(np.linalg.norm(np.diff(arc,axis=0),axis=1))]
SHELL0=99
SHELLH=v[-1]
prof=CubicSpline(v,arc,bc_type='natural')
foot=CubicSpline([0,3,9,18,26,34,42],[(112,3),(113,6),(111,12),(106,21),(104,29),(107,36),(112,40)])
hh=np.array([(177,86),(228,99),(275,119),(322,146),(354,184),(368,223),
             (365,253),(349,274),(319,279),(291,266),(267,253),(244,240)],float)
hv=np.r_[0,np.cumsum(np.linalg.norm(np.diff(hh,axis=0),axis=1))]
handle=CubicSpline(hv,hh)
HH=hv[-1]
def normalize(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-8)
def surface(uv,k,inside=0,with_tex=False):
    q=uv[...,0];t=uv[...,1]
    if k==3:
        m=handle(t)
        d=normalize(handle(t,1))
        u=q*pi/48
        width=14.6+5*np.exp(-((t-4)/29)**2)+3.2*np.exp(-((t-HH+2)/25)**2)+1.9*np.sin(pi*t/HH)
        s=width*np.sin(u)
        x=m[...,0]+s*d[...,1]
        y=m[...,1]-s*d[...,0]
        z=(1-2*inside)*np.cos(u)*(12+.24*(width-14))
        U=q+24; V=t
    else:
        r0=foot if k==2 else prof
        a=r0(t);d=normalize(r0(t,1))
        r=a[...,0];y=a[...,1]
        theta=q*tau/L-pi
        if k<2:
            # thinning wall and glazed petal profile
            f=np.clip((t-71)/(SHELLH-71),0,1)
            r=r+(1.0-np.cos(theta*14))*(.77*np.sin(f*pi)**2+.62*f)
            th=7.5+8*(1-f)**3
        else:th=10
        r=r-inside*th*d[...,1]
        y=y+inside*th*d[...,0]
        x=r*np.sin(theta);z=r*np.cos(theta)
        U=(q%L)*(1680/L)
        V=y
    xyz=np.stack([x,y,z],axis=-1)
    if with_tex:return xyz,np.stack([U,V],axis=-1)
    return xyz
def frame(uv,k,inside=0):
    a=normalize(surface(uv+(.01,0),k,inside)-surface(uv-(.01,0),k,inside))
    b=normalize(surface(uv+(0,.01),k,inside)-surface(uv-(0,.01),k,inside))
    if k<2:a=np.where((uv[...,1]<.1)[...,None],normalize(surface(uv+(.01,1.),k,inside)-surface(uv-(.01,1.),k,inside)),a)
    n=normalize(np.cross(a,b))
    b=np.cross(n,a)
    return np.stack([a,b,n],axis=-1)
def area(q):
    return .5*np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1))
def centroid(q):
    a=q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)
    return np.sum((q+np.roll(q,-1,axis=0))*a[:,None],axis=0)/(a.sum()*3)
def clip(poly,c,n):
    if not len(poly):return poly
    d=(poly-c)@n
    if d.max()<=0:return poly
    if d.min()>0:return poly[:0]
    out=[]
    for i,(p,x) in enumerate(zip(poly,d)):
        if (x<=0)!=(d[i-1]<=0):
            out.append(p+(poly[i-1]-p)*x/(x-d[i-1]))
        if x<=0:out.append(p)
    p=np.array(out)
    ds=np.linalg.norm(p-np.roll(p,1,axis=0),axis=1)
    return p[ds>1e-6]
def cells(seed,shape,indices):
    links=[[] for _ in seed]
    for a,b in Voronoi(seed).ridge_points:
        links[a].append(b)
        links[b].append(a)
    out=[]
    for i in indices:
        p=seed[i]
        q=shape(p) if callable(shape) else shape
        for j in links[i]:
            e=seed[j]
            q=clip(q,(p+e)*.5,e-p)
        if not len(q):raise ValueError(p)
        out.append(q if area(q)>0 else q[::-1])
    return out
def rect(x,y,w,h):
    return np.array([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],float)
def sources(rng):
    a=[]
    # periodic Voronoi field on an unwrapped surface of revolution
    seed=[]
    for j in range(6):
        for i in range(22):
            x=(i+.5+rng.uniform(-.44,.44))*L/22
            y=SHELL0+(j+.5+rng.uniform(-.42,.42))*(SHELLH-SHELL0)/6
            seed.append([x,y])
    seed=np.array(seed)
    poly=cells(np.vstack([seed,seed-[L,0],seed+[L,0]]),lambda p:rect(p[0]-180,SHELL0,360,SHELLH-SHELL0),range(len(seed)))
    for q in poly:a.append((0,q))
    for i in range(12):a.append((1,rect(i*L/12,0,L/12,SHELL0)))
    for i in range(14):a.append((2,rect(i*L/14,0,L/14,42)))
    for i in range(14):
        y=i*HH/14
        a.append((3,rect(-24,y,48,HH/14)))
    return a
def targets(rng):
    result=[]
    for kind,count in enumerate([52,34]):
        shape=paint.outline(kind)
        seed=[]
        if kind==1:seed.append((198,-270))
        while len(seed)<count:
            p=rng.uniform([12,-250],[423,295])
            if cv2.pointPolygonTest(shape.astype('f'),tuple(p),False)<0:continue
            d=np.min(np.linalg.norm(np.array(seed)-p,axis=1)) if seed else 100
            if d>20:seed.append(p)
        seed=np.array(seed)
        for i in range(3):
            polys=cells(seed,shape,range(len(seed)))
            seed=np.array([centroid(p) for p in polys])
        for side in [-1,1]:
            for p in polys:result.append((kind,side,p.copy() if side==1 else p[::-1]*[-1,1]))
    return result
def polydata(src,dst):
    sp=[];sr=[];sa=[];tp=[];ta=[]
    for k,q in src:
        uv=centroid(q)
        p=surface(uv,k)
        r=frame(uv,k)
        sp.append(p);sr.append(r)
        f=(surface(q,k)-p)@r
        sa.append(max(1,area(f[:,:2])))
    for kind,side,q in dst:
        tp.append(centroid(q));ta.append(area(q))
    sp=np.array(sp);tp=np.array(tp);sr=np.array(sr)
    # Match individual sizes; retain the sense of the upper shell becoming the forewings.
    a=sp.copy()
    a[:,0]=np.clip(a[:,0]*1.37,-345,345)
    a[:,1]=(a[:,1]-174)*1.26
    k=((a[:,None,:2]-tp[None,:,:])**2).sum(axis=2)
    k=k/45500+2.8*(np.log(np.array(sa)[:,None]/np.array(ta)[None,:])-.33)**2
    order=linear_sum_assignment(k)[1]
    return sp,sr,tp[order],[dst[j] for j in order]
def cycle(q):
    # Synchronize the start angle on two irregular rings.
    r=q-centroid(q)
    i=np.argmax(r[:,0]-.56*abs(r[:,1]))
    return np.roll(q,-i,axis=0)
def knotted(q,step):
    q=cycle(q)
    q=np.vstack([q,q[0]])
    length=np.linalg.norm(np.diff(q,axis=0),axis=1)
    t=np.r_[0,np.cumsum(length)]
    t=t/t[-1]
    ks=[]
    for i,d in enumerate(length):ks.extend(np.linspace(t[i],t[i+1],max(1,ceil(d/step)),endpoint=False))
    return q,t,ks
def profile(a,b,kind):
    q,s,k=knotted(a,[13,11,9,7][kind])
    p,t,l=knotted(b,13)
    grid=np.unique(np.sort(np.array(k+l).round(8)))
    def ring(x,u):
        return np.array([np.interp(grid,u,x[:,j]) for j in range(2)]).T
    return ring(q,s),ring(p,t)
def wingdata(q,kind,side,back):
    x=q[:,0];y=q[:,1]
    a=x*.029+side*y*.013
    b=x*.018-side*y*.025
    h1=2.9 if kind else 4.8
    h2=2.2 if kind else 2.9
    z=(0 if kind else 19)+np.sin(a)*h1+np.cos(b)*h2-(x*x*.00011+y*y*.000055)-back*5.5
    dx=h1*.029*np.cos(a)-.018*h2*np.sin(b)-x*.00022
    dy=side*(h1*.013*np.cos(a)+h2*.025*np.sin(b))-y*.00011
    n=normalize(np.stack([-dx,-dy,np.ones_like(x)],axis=1))*(1-2*back)
    return np.stack([x,y,z],axis=1),n
def build():
    rng=np.random.default_rng(620019)
    src=sources(rng)
    dst=targets(rng)
    sp,sr,tp,dst=polydata(src,dst)
    vtx=[];tri=[];blocks=[];kinds=[]
    total=0
    for piece,((k,q),(kind,side,p)) in enumerate(zip(src,dst)):
        center=sp[piece];r=sr[piece];tc=tp[piece]
        kinds.append([kind,side,k])
        a,b=profile(q,p,k)
        uv=centroid(q)
        m=len(a)
        layers=[4,6,5,4][k]
        weights=(np.arange(1,layers+1)[:,None,None]/layers)**.9
        st=np.vstack([uv,(uv+(a-uv)*weights).reshape(-1,2)])
        en=np.vstack([tc,(tc+(b-tc)*weights).reshape(-1,2)])
        # Fine waviness on fracture lines. Identical functions on either side of each join.
        if k==0:
            u=st[:,0]*tau/L;v=st[:,1]
            f=np.clip(np.minimum(v-SHELL0,SHELLH-v)*.13,0,1)
            st[:,0]+=1.81*np.sin(u*43+v*.13)*np.sin(u*58-v*.22)
            st[:,1]+=1.61*f*np.sin(v*.24-u*71)*np.cos(u*13+v*.055)
        # A clean gilded joint on the enamel wing
        x=abs(en[:,0]);y=en[:,1]
        en[:,0]+=side*.92*np.sin(x*.18+y*.16)*np.cos(x*.28-y*.12)
        en[:,1]+=.97*np.cos(y*.31+x*.14)*np.sin(y*.09-x*.17)
        d=np.r_[1,(1-weights[:,0,0]).repeat(m)]*max(9,sqrt(area(p)/pi))
        e=np.r_[1,(1-weights[:,0,0]).repeat(m)]*max(11,sqrt(area(q)/pi))
        n=len(st)
        # Triangulate fan as concentric homologous strips.
        ia=np.arange(m)
        ib=(ia+1)%m
        faces=[np.stack([ia*0,ia+1,ib+1],axis=1)]
        for j in range(layers-1):
            a0=1+j*m+ia;b0=1+j*m+ib
            faces.extend((np.stack([a0,a0+m,b0+m],axis=1),np.stack([a0,b0+m,b0],axis=1)))
        faces=np.vstack(faces)
        mats=[]
        for inner in [0,1]:
            ps,tex=surface(st,k,inner,True)
            ns=frame(st,k,inner)[:,:,2]*(1-2*inner)
            pt,nt=wingdata(en,kind,side,inner)
            # Avoid interpolation across the periodic seam.
            if k<3:tex[:,0]=st[:,0]*1680/L
            mi=(3 if k==3 else (0 if k==2 else inner))
            v=np.column_stack([(ps-center)@r,ns@r,pt,nt,tex,abs(en[:,0]),en[:,1]+360,d,e,np.full(n,mi),np.full(n,kind)])
            mats.append(v)
            vtx.append(v)
            tri.append(faces+total+inner*n)
        total+=n*2
        # Cut edge geometry. Lip and lower foot are polished radiused sections.
        u0,u1=mats[0][-m:],mats[1][-m:]
        t0=np.roll(u0,-1,axis=0);t1=np.roll(u1,-1,axis=0)
        a=st[-m:];an=np.roll(a,-1,axis=0)
        rim=np.zeros(m,bool)
        if k==0:rim=(abs(a[:,1]-SHELLH)<.01)&(abs(an[:,1]-SHELLH)<.01)
        if k==2:rim=(abs(a[:,1])<.01)&(abs(an[:,1])<.01)
        cap0=u0.copy();cap1=t0.copy();cap2=t1.copy();cap3=u1.copy()
        for ix in [0,6]:
            norm=normalize(np.cross(t0[:,ix:ix+3]-u0[:,ix:ix+3],u0[:,ix+3:ix+6]))
            for h in [cap0,cap1,cap2,cap3]:
                h[:,ix+3:ix+6]=norm
                h[:,18]=np.where(rim,4,2)
        caps=np.stack([cap0,cap1,cap2,cap3],axis=1)
        vtx.append(caps[~rim].reshape(-1,20))
        tri.append((np.arange((~rim).sum())[:,None,None]*4+np.array([[0,1,2],[2,3,0]])+total).reshape(-1,3))
        total+=4*(~rim).sum()
        if np.any(rim):
            Steps=5
            cap=caps[rim]
            cu=np.stack([u0[rim],t0[rim]],axis=1)
            cv=np.stack([u1[rim],t1[rim]],axis=1)
            out=[]
            for j in range(Steps+1):
                f=pi*j/Steps
                merge=cu+(cv-cu)*(.5-.5*math.cos(f))
                for ix in [0,6]:
                    bn=cap[:,:2,ix+3:ix+6]
                    merge[:,:,ix:ix+3]+=bn*(3.6 if ix==0 else 2)*math.sin(f)
                    merge[:,:,ix+3:ix+6]=normalize(bn*math.sin(f)+cu[:,:,ix+3:ix+6]*math.cos(f))
                merge[:,:,18]=4
                out.append(merge)
            vtx.append(np.stack(out,axis=1).reshape(-1,20))
            id0=total+np.arange(len(cap))[:,None]*2*(Steps+1)+np.arange(Steps)[None,:]*2
            tri.append((id0.flatten()[:,None,None]+np.array([[0,1,2],[2,1,3]])).reshape(-1,3))
            total+=2*(Steps+1)*len(cap)
        blocks.append(total)
    # arrays kept separate for fast, frame-specific poses
    print(f'{len(src)} porcelain pieces, {total} vertices, {sum(map(len,tri))} shell triangles')
    return dict(verts=np.vstack(vtx).astype('f'),faces=np.vstack(tri).astype('i'),
                 breaks=np.r_[0,blocks].astype('i'),kinds=np.array(kinds,'i'),sp=sp,sr=sr,tp=tp)
def intact():
    # A single continuous tessellation while intact. It avoids T-junctions when
    # the different curved Voronoi pieces still coincide in the first shot.
    verts=[];faces=[]
    def stitch(p,n,tex,mat):
        size=sum(map(len,verts))
        y,x=p.shape[:2]
        ij=np.arange(y-1)[:,None]*x+np.arange(x-1)[None,:]+size
        faces.append((ij.reshape(-1,1,1)+np.array([[0,1,x],[1,x,x+1]])).reshape(-1,3))
        v=np.zeros((x*y,16),'f')
        v[:,:3]=p.reshape(-1,3)
        v[:,3:6]=n.reshape(-1,3)
        v[:,6:8]=tex.reshape(-1,2)
        v[:,12]=mat;verts.append(v)
    for k,w,h,m in [(0,264,84,SHELLH),(2,180,27,42),(3,41,100,HH)]:
        u=np.linspace(-24,24,w) if k==3 else np.linspace(0,L,w)
        v=np.linspace(0,m,h)
        grid=np.stack(np.meshgrid(u,v),axis=2)
        for j in [0,1]:
            p,tex=surface(grid,k,j,True)
            n=frame(grid,k,j)[...,2]*(1-2*j)
            if k!=3:tex[:,-1,0]=1680
            stitch(p,n,tex,3 if k==3 else (0 if k==2 else j))
        if k!=3:
            uv=grid[-1 if k==0 else 0]
            f=frame(uv,k)
            p0=surface(uv,k)
            p1=surface(uv,k,1)
            a=np.linspace(0,pi,10)[:,None,None]
            up=f[None,:,:,1]*(1 if k==0 else -1)
            p=(p0+p1)*.5+(p0-p1)*.5*np.cos(a)+up*(3.6 if k==0 else 4.9)*np.sin(a)
            n=f[None,:,:,2]*np.cos(a)+up*np.sin(a)
            stitch(p,n,np.zeros(p.shape[:2]+(2,)),4)
    return np.vstack(verts),np.vstack(faces).astype('i')
def mesh():
    cache=Path('cache/pieces.npz')
    cache.parent.mkdir(exist_ok=True)
    if not cache.exists() or cache.stat().st_mtime<max(Path(__file__).stat().st_mtime,Path(paint.__file__).stat().st_mtime):
        a=build()
        np.savez(cache,**a)
        return a
    with np.load(cache) as x:return dict(x)
if __name__=='__main__':print(mesh()['kinds'].shape)
