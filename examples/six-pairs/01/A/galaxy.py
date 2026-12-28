"""A tilted galaxy, spiral density waves, dust and the incandescent bulge."""
from util import *
from sky import points,flare,fbmap

def wake(t):
    return ss(3.6,8.66,t)
def galaxy_view(t):
    zoom=ss(5.13,8.9,t)
    x=647+pan(t)
    y=horizon(t)-453+58*(1.-ss(4.9,8.36,t))
    radius=430+168*zoom+58*ss(7.31,11.44,t)
    phi=-.474+.053*zoom
    spin=3.85*(ss(3.27,8.46,t)-1.)+(t-9.71)*.151
    squeeze=.401+.121*(1.-zoom)
    c,s=np.cos(spin),np.sin(spin)
    a,b=np.cos(phi),np.sin(phi)
    M=np.array([[a,-b],[b,a]])@np.array([[1,0],[0,squeeze]])@np.array([[c,-s],[s,c]])
    return x,y,radius,phi,M

def disk(size=1750,ppu=620):
    I,J=grid(size)
    X=(I-size*.5)/ppu;Y=(J-size*.5)/ppu
    r=rng(149)
    shape=(size,size)
    mag=fb(shape,8,8,r,8,.66)
    warp=fb(shape,12,12,r,7,.58)
    dust=fb(shape,29,29,r,8,.72)
    speck=fb(shape,93,93,r,6,.76)
    R=np.sqrt(X*X+Y*Y)
    angle=np.arctan2(Y,X)
    angle+=4.19*np.log(R+.182)-.75+.11*warp+.083*mag+.029*dust
    base=.5+.5*np.cos(2*angle)
    strand=(.5+.5*np.cos(4*angle-.74+.57*mag+.45*warp))**5
    filament=(.5+.5*np.cos(10*angle+1.4*warp-.26*dust))**6
    line=(.5+.5*np.cos(2*angle-.69+.23*warp+.21*mag))**13
    arc=base**3*(.55+.18*warp+.06*dust)+strand*.28+filament*.12
    cover=ss(1.314,.67,R-.04*mag-.015*dust)
    brightness=np.exp(-1.14*R)*cover
    dustlane=ss(.27,1.12,line*.64+.32*dust+.08*speck+.23*warp)
    lane2=ss(.23,.93,.3*dust+.21*speck)
    # Dense windings are interrupted by clouds and cold dust.
    arm=(.24+.78*arc+.45*base**.47+.15*dust+.09*speck+.2*mag)
    density=np.maximum(0.,arm)*brightness*(1.-.81*dustlane)
    core=np.exp(-np.square(R/.383))
    gas=blend((36,99,171),(123,80,162),sat(.54+mag*.22-dust*.16+.18*warp))
    gas=blend(gas,(255,181,102),sat(core*1.41+.16*mag+.09*speck))
    col=gas*density[...,None]*.95
    col+=vec(52,100,168)*(brightness*(base**3+.29*strand)*sat(.65+.24*dust+.12*warp)*(1.-lane2))[...,None]
    col+=vec(102,47,79)*(brightness*sat(.54*mag+.34*dust+.32*speck)*ss(.19,.56,R))[...,None]
    col+=(density**1.3*ss(.54,1.7,arm+.15*speck)*.38)[...,None]*[134,194,246]
    col+=((.71*core+.25*np.exp(-np.square(R/.78)))*(.95-.61*dustlane))[...,None]*[128,70,42]
    col+=(np.exp(-np.square(R/.164))*(1.-dustlane*.46))[...,None]*[217,131,67]
    opacity=(.49*dustlane+.27*lane2)*cover*ss(.08,.41,R)
    p=np.maximum(0.,(density**1.11+.077*brightness+.042*core)*(1.-.79*dustlane))
    # Resolve a surface of fine stars, integrated in the texture before projection
    n=249000
    cdf=np.cumsum(p.ravel(),dtype='f8')
    ids=np.searchsorted(cdf,r.random(n)*cdf[-1])
    sx=(ids%size+r.random(n)).astype('f4');sy=(ids//size+r.random(n)).astype('f4')
    amt=(r.power(.52,n)**1.64*.89).astype('f4')
    tint=blend((124,191,254),(255,224,175),r.random(n))
    rad=r.uniform(1.14,2.19,n).astype('f4')
    points(col,sx,sy,amt,tint,rad)
    # Prefilter for the inclined disk
    pkt=np.dstack([col,opacity]).astype('f4')
    pkt=cv2.GaussianBlur(pkt,(5,5),.73)
    return pkt,cdf

class Galaxy:
    def __init__(self):
        self.size=1750
        self.ppu=620
        self.disk,self.cdf=disk(self.size,self.ppu)
        self.q=rng(2183)
        self.n=8100
        self.u,self.v,self.thick=self.sample(self.n)
        self.tint=blend((147,204,255),(255,222,167),self.q.power(.82,self.n))
        self.phase=self.q.uniform(0,tau,self.n).astype('f4')
        self.freq=self.q.uniform(.87,5.,self.n).astype('f4')
        self.lum=self.q.power(.43,self.n).astype('f4')
        self.rad=self.q.uniform(1.28,2.8,self.n).astype('f4')
        self.bright=np.where(self.lum>.985)[0]
    def sample(self,n):
        q=self.q
        k=np.searchsorted(self.cdf,q.uniform(0,self.cdf[-1],n))
        u=(k%self.size+q.random(n)-self.size*.5)/self.ppu
        v=(k//self.size+q.random(n)-self.size*.5)/self.ppu
        thick=q.standard_normal(n)*.019*q.exponential(.87,n)
        return tuple(a.astype('f4') for a in (u,v,thick))
    def project(self,t,u,v,thick):
        x,y,r,phi,M=galaxy_view(t)
        X=x+r*(M[0,0]*u+M[0,1]*v-thick*np.sin(phi))
        Y=y+r*(M[1,0]*u+M[1,1]*v+thick*np.cos(phi))
        return X.astype('f4'),Y.astype('f4')
    def render(self,sky,t):
        if t<4.82:return
        x,y,r,phi,M=galaxy_view(t)
        h=int(horizon(t))
        a=sky[:h]
        old=a.copy()
        u=ss(4.82,8.36,t)
        b=ss(5.8,8.31,t)
        I,J=grid(1200,h)
        U=(I-x)*np.cos(phi)+(J-y)*np.sin(phi)
        V=(J-y)*np.cos(phi)-(I-x)*np.sin(phi)
        R=np.sqrt(U*U+(V*2.295)**2)/r
        out=M*(r/self.ppu)
        offset=np.array([x,y])-out@np.array([self.size*.5,self.size*.5])
        m=np.column_stack([out,offset])
        plate=cv2.warpAffine(self.disk,m,(1200,h),flags=cv2.INTER_LINEAR)
        # The outer arms ignite as the spray reaches them.
        grow=ss(5.21+R*1.04,7.48+R*.91,t)
        plate*=grow[...,None]
        plate[...,:3]*=np.array([1.,.97,.96],np.float32)
        plate[...,:3]*=1.-np.exp(-R[...,None]**2/.113)*np.array([.035,.19,.45],np.float32)
        a*=1.-plate[...,3:]
        a+=plate[...,:3]*.545
        a+=np.exp(-R[...,None]**2*3.14)*np.array([32,28,57],np.float32)*u
        # Dense spherical central cluster
        bulge=U*U+(V*1.32)**2
        d=np.exp(-bulge/(r*.119)**2)+3.14*np.exp(-bulge/(r*.045)**2)
        amount=u**1.87*(1.+.47*np.exp(-((t-8.14)/.32)**2))
        a+=d[...,None]*amount*[155,91,25]
        a+=(np.exp(-np.square(V/3.4)-np.square(U/210))*amount)[...,None]*[69,45,23]
        X,Y=self.project(t,self.u,self.v,self.thick)
        k=.22+.78*(.5+.5*np.sin(self.phase+t*self.freq))**2
        power=self.lum*k*ss(5.6,8.44,t)
        points(a,X,Y,power,self.tint,self.rad)
        for j in self.bright:flare(a,X[j],Y[j],power[j]*1.47,self.tint[j],13.+18.*power[j])

        # Earth's satellite occludes the distant spiral.
        disc=ss(62.,59.,np.sqrt((I-(pan(t)+246.))**2+(J-(horizon(t)-514.))**2))
        opacity_over(a,old,disc)
        fade=ss(h-80,h,J)
        opacity_over(a,old,fade)
if __name__=='__main__':
    import time
    from sky import Night
    from sea import Ocean
    t0=time.time();night=Night();sea=Ocean();g=Galaxy()
    print(time.time()-t0)
    for t in (6.5,7.4,8.44,9.95):
        t0=time.time()
        a=night.render(t)
        a*=1.-.38*ss(4.38,8.1,t)
        g.render(a,t)
        sea.render(a,t)
        save('gal%.2f.png'%t,a)
        print(t,time.time()-t0)
