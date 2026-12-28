"""Deep focus layers. Light behind a bamboo screen and lacquered water on the soundstage."""
import numpy as np
import cv2,math
from math import sin,cos,sqrt
from numba import njit
from motion import HIT,ease,ramp,camera,project
from optics import sat,sm
cv2.setNumThreads(1)
def scaled(x,k):return cv2.resize(x,(k,k),interpolation=cv2.INTER_CUBIC)
def norm2(x):return (x-x.mean())/(x.std()+1.e-6)
def mist(rng,k,layers):
    s=0
    for h,w,a in layers:
        s=s+scaled(rng.normal(size=(h,w)).astype('f'),k)*a
    return norm2(s)
def garden():
    rng=np.random.default_rng(728)
    k=860
    x,y=np.meshgrid(np.linspace(-260,1460,k,dtype='f'),np.linspace(-260,1460,k,dtype='f'))
    haze=mist(rng,k,[(7,7,1.21),(15,13,.56),(29,33,.24),(78,87,.109),(212,287,.044)])
    cloud=mist(rng,k,[(6,11,1),(16,27,.44),(41,54,.12)])
    make=lambda z:np.asarray(z,dtype='f')
    # Deliberately uneven falloff of the high window. Blue-green in the far room,
    # mossy yellow in the direct rays, nearly black below the distant horizon.
    def blob(px,py,sx,sy):return np.exp(-(((x-px)/sx)**2+((y-py)/sy)**2))
    i=blob(612,476,739,651)
    a=blob(296,54,572,706)
    b=blob(1040,729,275,358)
    u=blob(696,612,408,438)
    air=make([2.1,6.2,10.3])+i[:,:,None]*make([4.5,22.,27.3])
    air+=a[:,:,None]*make([6.1,18.5,14.3])
    air+=b[:,:,None]*make([5.,14.5,13.5])
    air+=u[:,:,None]*make([0.,10.6,13.2])
    air*=np.clip((1.+.123*haze+.105*cloud)[:,:,None],.47,1.48)
    q=x-y*.65
    v=.14*blob(375,294,422,561)
    for xx,width,pw in [(-112,14,.43),(-61,23,.67),(-21,71,.39),(67,114,.88),(127,30,.34),(254,49,.47),(349,22,.16),(382,56,.51)]:
        w=width+.053*np.maximum(0,y)
        v+=pw*np.exp(-((q-xx)/w)**2)
    v=np.maximum(0,v*(.97+.10*haze)*np.exp(-(y+60)/680))
    air+=v[:,:,None]*make([43,60,48])
    air+=blob(253,-86,290,277)[:,:,None]*make([21,21,11])
    # A few broad occluding stalks far beyond focus.
    for t,sl,w,a1 in [(121,.112,13,.35),(89,-.08,37,.24),(1035,.15,53,.42),(1073,.15,26,.22),
                (718,.053,31,.19),(745,.057,12,.12),(804,-.096,11,.23),(541,.03,49,.2)]:
        air*=1-(.58*a1*np.exp(-((x-t+sl*y)/w)**2))[:,:,None]
    def frond(layer,p,theta,L,width):
        end=p+np.array([cos(theta),sin(theta)])*L
        vec=(end-p)/L
        perp=np.array([-vec[1],vec[0]])
        t=np.linspace(0,1,24)[:,None]
        bow=rng.uniform(-1,1)*.14*L
        mid=p+t*L*vec+bow*perp*np.sin(t*np.pi)
        w=width*(np.sin(t**.895*np.pi)**.8)
        a=np.vstack([mid+w*perp,(mid-w*perp)[::-1]])
        cv2.fillPoly(layer,[np.round((a+260)*.5).astype('i')],1.)
    for idx,(initial,angle,L,opacity,blur,n) in enumerate([
            ((1400,-82),2.53,728,.57,9,15),
            ((1250,-48),1.78,540,.71,13,18),
            ((-115,261),.09,312,.49,11,15),
            ((1493,330),2.0,402,.63,10,14),
            ((24,-230),.51,680,.43,13,18),
            ((-134,721),-.26,311,.62,10,13),
            ((1250,240),2.39,270,.45,8,14),
            ((1276,890),2.63,379,.47,18,13)]):
        layer=np.zeros((k,k),'f')
        pts=[]
        for t in np.linspace(0,1,51):
            p=np.array(initial)+np.array([cos(angle),sin(angle)])*L*t
            p[1]+=59*sin(t*2)
            pts.append(((p+260)*.5).astype(int))
        cv2.polylines(layer,[np.array(pts)],False,1.,4)
        for j in range(n):
            a0=j/n
            center=pts[int(a0*50)]*2.-260
            a2=angle+(-1 if j%2==1 else 1)*rng.uniform(.21,1.26)
            frond(layer,center,a2,rng.uniform(119,253),rng.uniform(11,39))
        mask=cv2.GaussianBlur(layer,(0,0),blur)
        air*=1.-(mask*opacity)[:,:,None]
    # Defocused opening in the screen. Soft discs cluster loosely rather than a uniform sprinkle.
    for n,x0,y0,size,blur,tone in [(52,165,139,26,7,[1.,.89,.65]),(28,959,112,19,5,[.52,.86,.84]),
                                (23,1004,725,35,10,[.9,.72,.47]),(31,145,688,27,8,[.46,.84,1.])]:
        layer=np.zeros_like(air,'f')
        for i1 in range(n):
            px,py=rng.normal([x0,y0],[142,176])
            r=int(abs(rng.normal(size,size*.56))*.5)+1
            c=((round((px+260)*.5)),int((py+260)*.5))
            col=make(tone)*rng.uniform(1,24)
            cv2.circle(layer,c,r,tuple(map(float,col)),-1)
            cv2.circle(layer,c,r,tuple(map(float,col*1.7)),1)
        air+=cv2.GaussianBlur(layer,(0,0),blur)
    return np.ascontiguousarray(air,'f')
def lacquer():
    rng=np.random.default_rng(791)
    k=1000
    # Index by world-space X and Z, stretched cross-illumination.
    a=mist(rng,k,[(40,21,1),(82,47,.59),(217,64,.17),(474,130,.15)])
    b=mist(rng,k,[(612,36,1),(376,43,.85),(289,76,.84),(999,137,.41)])
    c=mist(rng,k,[(8,8,1),(18,17,.58),(41,32,.36)])
    return np.stack([a,b,c],axis=2)
@njit(cache=True,fastmath=True)
def splat(buf,p,rx,ry,density):
    for i in range(len(p)):
        x,y=p[i]
        X,Y=rx[i],ry[i];d=density[i]
        for j in range(max(0,int(y-2.3*Y)),min(len(buf),int(y+2.3*Y)+1)):
            a=(y-j)/Y
            for k in range(max(0,int(x-2.3*X)),min(len(buf),int(x+2.3*X)+1)):
                b=(x-k)/X
                buf[j,k]+=d*math.exp(-a*a-b*b)
def shadow_map(pose,cam):
    p=pose[0].copy()
    out=np.zeros((300,300),'f')
    for i in range(2):
        h=p[:,1]
        shadow=p.copy()
        if i:
            shadow[:,0]+=h*.73
            shadow[:,2]-=h*.56
            intensity=.004+.20*np.exp(-h/64)
            r=47+h*.36
        else:
            intensity=.0038+.31*np.exp(-h/78)
            r=47+h*.41
        shadow[:,1]=0.
        p2=project(shadow,cam)/4
        dy=cam[0][1]/np.linalg.norm(shadow-cam[0],axis=1)
        splat(out,p2,r/4.,r*dy*.25,intensity)
    return np.exp(-np.minimum(out,2.3))
@njit(cache=True,fastmath=True)
def lookup(F,u,v,c):
    i=max(0,min(F.shape[1]-2,int(u)))
    j=max(0,min(F.shape[0]-2,int(v)))
    a=sat(u-i);b=sat(v-j)
    return ((1-a)*F[j,i,c]+a*F[j,i+1,c])*(1-b)+((1-a)*F[j+1,i,c]+a*F[j+1,i+1,c])*b
@njit(cache=True,fastmath=True)
def backdrop(air,surf,mirror,ao,cam,shift,halt,f):
    cx,cy,cz,c,s,fn=cam
    center=600+fn*(cy*c-cz*s)/(cy*s+cz*c)
    frame=np.zeros((1200,1200,3),np.float32)
    age=f-HIT
    impact=math.exp(-((age-3)/4.5)**2)
    cold=sm((age-27)*.033)*sm((142-age)*.026)
    wave0=max(0.,age)*17.
    strength=sm(age/4)*math.exp(-max(age,0)/79.)
    awaken=sm((age-39)*.018)
    for y in range(1200):
        v=(600-y)/fn
        d=cy/max(.05,s-c*v)
        z=cz-(c+s*v)*d
        floor=sm((y-center+395)/281)
        q=(y+260-shift)*.5
        t=min(999,max(0,int((z+2800)*.25)))
        for x in range(1200):
            u=(x+260-halt)*.5
            r=lookup(air,u,q,0);g=lookup(air,u,q,1);b=lookup(air,u,q,2)
            if cold>.001 or awaken>.001:
                k=math.exp(-((x-615)/400.)**2-((y-574)/381.)**2)
                r+=k*(cold*11+awaken*2)
                g+=k*(cold*9+awaken*14)
                b+=k*(cold*4+awaken*18)
            if floor>0:
                X=(x-600)/fn*d
                ix=min(999,max(0,int((X+2000)*.25)))
                grain=surf[t,ix,0];silk=surf[t,ix,1];broad=surf[t,ix,2]
                pool=math.exp(-((X+41.)/711.)**2-((z-30.)/798.)**2)
                line=math.exp(-((X+418.-z*.13)/259.)**2)
                gleam=math.exp(-((X-424.+z*.093)/167.)**2)
                r0=3.+r*.115+8*pool+8*line+9.5*gleam
                g0=7.+g*.158+31*pool+26*line+16*gleam
                b0=11.+b*.21+31*pool+28*line+16*gleam
                mottled=.89+.044*silk+.081*grain+.122*broad
                shadow=ao[min(299,y//4),min(299,x//4)]
                lit=mottled*shadow
                r0*=lit;g0*=lit;b0*=lit
                radius=math.sqrt((X-17.)**2+(z+26.)**2)
                delta=radius-wave0
                amp=strength*math.exp(-(delta/(95.+max(0.,age)*1.8))**2)
                surfphase=delta*.092+.20*grain+.008*z
                surge=amp*math.sin(surfphase)
                ring=max(0.,math.cos(surfphase))**11*amp
                edge=math.exp(-(delta/8.)**2)*strength
                if age>4 and age<124:
                    delta2=radius-(age-5)*10.3
                    amp2=.53*strength*math.exp(-(delta2/111.)**2)
                    surge+=amp2*math.sin(delta2*.141)
                    ring+=amp2*max(0.,math.cos(delta2*.141+.31*grain))**12
                k=(1.+.16*silk+.18*grain+.15*broad)*(.17+.75*gleam+.51*line+.29*pool)
                ring*=k
                edge*=k
                light=impact*math.exp(-(radius/236.)**2)
                glimmer=sm((grain+.7*silk-1.15)*.49)*lit*(13+13*line+11*gleam)
                # The faint original ripples fade under the much larger impact wave.
                if age<9 or age>79:
                    startWave=(1.-sm((age+12.)*.052))+sm((age-79)*.023)*.81
                    h0=radius-194.-5.05*f if age<9 else radius-87.-3.86*(age-89)
                    w0=math.exp(-(h0/209.)**2)*startWave*(.64+.143*grain+.26*math.cos(.014*X+.005*z+.052*f))
                    motion=math.cos(h0*.079+.29*grain+.45*math.cos(.015*h0)+.05*silk)
                    glimmer+=w0*(34*max(0.,motion)**14-6*motion)*(.18+.38*pool+.76*line+.32*gleam)
                r0+=ring*79+edge*126+light*187+glimmer
                g0+=ring*123+edge*91+light*119+glimmer*1.66
                b0+=ring*139+edge*44+light*51+glimmer*2.3
                # A distorted, softened mirror image and subdued blue Fresnel tint.
                dy=grain*1.14+silk*1.34+surge*14.7
                rx=(x+1.14*grain+surge*7.)*mirror.shape[1]/1200
                ry=(y+dy)*mirror.shape[0]/1200
                factor=(.33+.021*silk+.04*grain)*(1-.54*abs(surge))*(.61+.39*shadow)
                r0+=lookup(mirror,rx,ry,0)*factor*.74
                g0+=lookup(mirror,rx,ry,1)*factor*.91
                b0+=lookup(mirror,rx,ry,2)*factor
                r+=(r0-r)*floor;g+=(g0-g)*floor;b+=(b0-b)*floor
            frame[y,x,0]=r;frame[y,x,1]=g;frame[y,x,2]=b
    return frame
class Garden:
    def __init__(self):
        self.bg=garden()
        self.surface=lacquer()
    def plate(self,f,cam,pose,mirror):
        C,R,z=cam
        p=project(np.array([0.,0.,0.]),cam)[1]
        h=np.r_[C,R[1,1],R[2,1],z].astype('f')
        ao=shadow_map(pose,cam)
        ao=cv2.GaussianBlur(cv2.resize(ao,(300,300)),(5,5),1.1)
        mirror=cv2.GaussianBlur(mirror,(0,0),1.22,sigmaY=2.45)
        return backdrop(self.bg,self.surface,mirror,ao,h,(p-992)*.32+11*sin(.027*f),23*cos(.021*f),f)
if __name__=='__main__':
    import motion,paint,optics,sys,time
    t=motion.Stage()
    lens=optics.Lens(paint.make())
    room=Garden()
    for j in sys.argv[1:]:
        f=int(j)
        start=time.time()
        v,tri,pose=t.geometry(f);cam=camera(f)
        rgb,z,mirror,shadow=lens.view(v,tri,cam,w=1400)
        bg=room.plate(f,cam,pose,mirror)
        alpha=cv2.resize((z>0).astype('f'),(1200,1200),interpolation=cv2.INTER_AREA)
        rgb=cv2.resize(rgb,(1200,1200),interpolation=cv2.INTER_AREA)
        out=rgb+bg*(1-alpha[:,:,None])
        cv2.imwrite(f'cache/env{f}.png',np.clip(out,0,255).astype('uint8')[:,:,::-1])
        print(j,round(time.time()-start,3))
