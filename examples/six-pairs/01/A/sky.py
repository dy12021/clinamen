"""Procedural atmosphere and geometry of the tidal islands."""
from util import *

@njit(cache=True)
def points(a,x,y,strength,color,radius):
    # compact, continuous reconstruction filter. radius is the cutoff.
    h,w=a.shape[:2]
    for k in range(len(x)):
        if strength[k]<.002:continue
        R=radius[k]
        X=x[k];Y=y[k]
        if X+R<0 or Y+R<0 or X-R>=w or Y-R>=h:continue
        for j in range(max(0,int(Y-R)),min(h,int(Y+R+1))):
            q=((j-Y)/R)**2
            for i in range(max(0,int(X-R)),min(w,int(X+R+1))):
                p=1.-((i-X)/R)**2-q
                if p<=0:continue
                z=p*p*p*strength[k]
                for c in range(3):a[j,i,c]+=color[k,c]*z
@njit(cache=True)
def flare(a,x,y,k,color,r):
    h,w=a.shape[:2]
    X=int(x);Y=int(y)
    for j in range(max(0,Y-int(r)),min(h,Y+int(r)+1)):
        for i in range(max(0,X-int(r)),min(w,X+int(r)+1)):
            dx=abs(i-x);dy=abs(j-y)
            d=math.sqrt(dx*dx+dy*dy)
            q=max(0.,1.-d/r)
            if q<=0.:continue
            b=math.exp(-.025*d*d)
            v=math.exp(-dx*dx*(.73+dy*.14))+math.exp(-dy*dy*(.73+dx*.14))
            v+=.21*math.exp(-((dx-dy)**2*1.1)-.027*d*d)
            amt=k*(q*q*q*v+.32*b)
            a[j,i,0]+=amt*color[0];a[j,i,1]+=amt*color[1];a[j,i,2]+=amt*color[2]

def fbmap(a,x,y):
    return cv2.remap(a,x.astype('f4'),y.astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def atmosphere():
    h,w=1024,1500
    I,J=grid(w,h)
    x=I-146;y=J-960
    q=rng(420)
    # Violet zenith, prussian blue and a rim of warm air
    g=[(-980,(3,5,21)),(-730,(6,12,38)),(-475,(14,26,65)),(-268,(29,62,106)),(-150,(60,102,139)),(-68,(141,134,154)),(-14,(233,174,144)),(3,(240,208,153))]
    base=np.stack([curve(y,*[(b,c[j]) for b,c in g]) for j in range(3)],axis=-1)
    sky=np.repeat(base.astype('f4'),w,axis=1)
    wind=fb((h,w),3,3,q,9,.62)
    field=fb((h,w),5,7,q,9,.6)
    mist=fb((h,w),6,6,q,9,.71)
    broad=fb((h,w),2,2,q,8,.56)
    knot=fbmap(field,I+wind*36,J+broad*44)
    f=np.exp(-((y+.47*x+190+41*wind)/185)**2)
    sky+=f[...,None]*sat(.36+.18*mist+.14*field+.12*knot)[...,None]*[38,34,54]
    sky+=np.exp(-((y+.61*x+139+17*wind)/165)**2)[...,None]*sat(-knot*.6+mist*.18)[...,None]*[8,13,21]
    sky+=np.exp(-((x-174)/326)**2-((y+288)/208)**2)[...,None]*[-12,20,22]
    sky+=np.exp(-((x-1055)/411)**2-((y+190)/248)**2)[...,None]*[22,-6,17]
    # Dense pinhead stars with a soft concentration along the distant arm
    n=11800
    sx=q.uniform(0,w,n).astype('f4');sy=q.uniform(0,944,n).astype('f4')
    lum=q.power(.53,n).astype('f4')**1.4
    density=f[sy.astype(int),sx.astype(int)]
    amt=(lum*(.42+.59*density)*ss(947,737,sy)).astype('f4')
    rad=(1.14+q.power(.65,n)*.88).astype('f4')
    cols=blend((125,192,242),(255,222,183),q.uniform(.04,.8,n))
    points(sky,sx,sy,amt,cols,rad)
    # First-quarter moon, relief and earthshine
    dx=x-246.;dy=y+514.
    d=np.sqrt(dx*dx+dy*dy)
    moon=61.
    sky+=np.exp(-d[...,None]/109)*[37,53,71]+np.exp(-np.square(d[...,None]/88))*[62,56,39]
    sky+=np.exp(-np.square((d[...,None]-112)/2.4))*[3,5,7]
    sky+=np.exp(-np.square((d[...,None]-174)/14))*[2,3,5]
    normal_z=np.sqrt(sat(1.-(d/moon)**2))
    lit=(-dx*.59+dy*.61)/moon-normal_z*.53
    craters=fb((h,w),67,44,q,6,.64)
    unlit=blend((26,39,73),(118,147,170),.37+.22*(d/moon)**4+.048*craters+.042*wind)
    unlit+=np.exp(-np.square((d[...,None]-moon)/1.4))*[84,69,61]
    disk=blend(unlit,blend((278,213,144),(493,424,326),sat(lit*1.36+.22*craters+.12*field)),ss(-.006,.023,lit))
    opacity_over(sky,disk,ss(moon+.68,moon-.56,d))
    # Windswept cloud banks, varying the density through three layers
    clouds=np.zeros((h,w,4),np.float32)
    for i in range(3):
        cloud=fb((h,w),4+i*2,19+i*7,q,8,.57)
        detail=fb((h,w),9,16,q,9,.64)
        xo=I+field*21+mist*3
        yo=J+wind*(10-i*2)+.003*(x-600)*(i-3)
        cloud=fbmap(cloud,xo,yo)+.35*detail
        z=cloud*.53-((y+111-i*28+np.cos(.008*x+i)*34)/float(106-i*17))**2
        z+=.4-.56*np.exp(-((x-650)/293)**2)+(.5-i*.19)*np.cos(.004*x+i)
        opacity=ss(-.11,.37,z)*(.64+.11*i)
        shadow=ss(.1,.65,z)
        light=sat(.32+.48*cloud+.3*detail)
        plate=blend((47-8*i,57-7*i,105-8*i),(139,109,154),sat(.56-.24*cloud+.28*wind))
        plate+=np.exp(-np.square((y[...,None]+39)/75))*[56,33,16]
        edge=ss(.39,.002,z)*sat(.35+detail*.27+.46*ss(-251,-41,y))
        plate=blend(plate,(255,192,157),edge*.86)
        clouds[...,:3]=blend(clouds[...,:3],plate,opacity)
        clouds[...,3]+=opacity*(1-clouds[...,3])
    # A low chain of outcrops
    for layer in range(3):
        a=fb((8,w),9,2,q,7,.67)[:1]+fb((1,w),130,1,q,3,.68)*.27
        b=fb((8,w),28,2,q,6,.67)[:1]
        mask=(np.exp(-((x+45)/(260-layer*68))**2)+np.exp(-((x-1240)/(257-layer*72))**2))
        rough=sum(cv2.resize(q.standard_normal((1,28*(2**k)),dtype="f4"),(w,1),interpolation=cv2.INTER_LINEAR)*(.65**k) for k in range(7))
        ht=(50-layer*8+16*a+6*b+9*rough)*mask + (11-5*layer)+2.7*a+1.62*rough
        island=ss(-.7,.5,y+ht)
        paint=blend((25+24*(2-layer),37+24*(2-layer),66+25*(2-layer)),(171,140,158),.54*ss(-48,-3,y)-.113*a-.036*b)
        clouds[...,:3]=blend(clouds[...,:3],paint,island)
        clouds[...,3]+=island*(1-clouds[...,3])
    return sky,clouds

class Night:
    def __init__(self):
        self.sky,self.clouds=atmosphere()
        q=rng(594)
        self.n=750
        self.sx=q.uniform(-55,1270,self.n)
        self.sy=q.uniform(-930,-154,self.n)
        self.s=q.uniform(0.,2*pi,self.n)
        self.freq=q.uniform(1.54,4.6,self.n)
        self.l=q.power(.6,self.n)
        self.r=1.33+q.random(self.n)*1.47
        self.tint=blend((129,198,255),(255,222,180),q.random(self.n))
        self.bright=np.where(self.l>.966)[0]
    def render(self,t):
        H=horizon(t);P=pan(t)
        sky=cv2.warpAffine(self.sky,np.array([[1,0,P-146],[0,1,H-960]]),(1200,1200),flags=cv2.INTER_CUBIC)
        cloud=cv2.warpAffine(self.clouds,np.array([[1,0,P-146+t*3.2],[0,1,H-960]]),(1200,1200),flags=cv2.INTER_CUBIC)
        a=.43+.57*(np.sin(self.s+t*self.freq)*.5+.5)**2
        points(sky,self.sx+P,self.sy+H,a*self.l,self.tint,self.r)
        for i in self.bright:
            flare(sky,self.sx[i]+P,self.sy[i]+H,.86*a[i],self.tint[i],self.r[i]*8.)
        sky[:,:,:]*=1.-cloud[...,3:]
        sky+=cloud[...,:3]
        return sky
if __name__=='__main__':
    sky=Night()
    save('aether.png',sky.render(3.46)[:811])
