"""The suspended water beads keep their identity as they become stars."""
from util import *
from spray import surface_track
from whale import Skeleton,make_fluke
from galaxy import galaxy_view
from sky import flare,points

@njit(cache=True)
def trailing(im,X,Y,oldX,oldY,k,color,r,phase):
    h,w=im.shape[:2]
    for i in range(len(X)):
        if k[i]<.013:continue
        x=X[i];y=Y[i]
        if x<-12 or x>w+12 or y<-12 or y>h+12: continue
        dx=oldX[i]-x;dy=oldY[i]-y
        d=math.sqrt(dx*dx+dy*dy)
        radius=r[i]
        n=max(1,min(64,int(d*1.12)+1))
        amp=k[i]*(1.+.22*math.sqrt(d))/n
        for m in range(n):
            u=m/n;xx=x+dx*u;yy=y+dy*u
            size=radius*(1.-.29*u);f=amp*(1.-u*u)
            for j in range(max(0,int(yy-size)),min(h,int(yy+size+1))):
                q=((j-yy)/size)**2
                for a in range(max(0,int(xx-size)),min(w,int(xx+size+1))):
                    p=1.-((a-xx)/size)**2-q
                    if p<=0:continue
                    b=p*p*f
                    im[j,a,0]+=b*color[i,0];im[j,a,1]+=b*color[i,1];im[j,a,2]+=b*color[i,2]

def tail_table():
    table=[];times=np.arange(2.21,4.71,.014)
    for t in times:
        a=Skeleton(t)
        # Samples on the trailing edge of both lobes
        s=np.linspace(-1,1,82)
        m=np.abs(s)
        x=.975+.019*np.sin(m*4.)
        y=.007*np.cos(m*pi)-.006
        z=.184*s
        p=a.project(a.bend(vec(x,y,z)[None]))[0]
        p[:,0]-=pan(t);p[:,1]-=tide(t)
        table.append(p)
    return times,np.array(table)

class Ascension:
    def __init__(self,g):
        q=rng(1476)
        self.g=g
        n1=4350;n2=13800;n3=24700
        n=n1+n2+n3
        self.n=n
        # Bundles preserve the character of individual jets.
        early=np.arange(n)<n1
        late=np.arange(n)>=n1+n2
        body=~(early|late)
        cl=q.integers(0,86,n)
        jet=q.uniform(-1.,1.,86)[cl]
        angle=q.uniform(0.,tau,86)[cl]
        times=q.uniform(0,1,86)[cl]
        birth=np.where(early,1.27+times*1.48,np.where(late,4.65+times*1.40,2.78+times*1.46))
        birth+=q.standard_normal(n)*.073
        X,R=surface_track(birth,True)
        X0,R0=surface_track(birth,False)
        X[early]=X0[early];R[early]=R0[early]
        X+=np.cos(angle)*R+q.standard_normal(n)*9.
        Y=np.sin(angle)*R*.16+q.standard_normal(n)*6.
        vx=np.cos(angle)*q.uniform(107,271,n)+q.standard_normal(n)*17.
        vy=-q.uniform(310,550,n)-jet*96.
        # As the tail flicks clear, it flings the first long arc up and over.
        ts,table=tail_table()
        bs=birth[body]
        ti=np.clip(np.searchsorted(ts,bs),1,len(ts)-1)
        ix=(np.clip(jet[body]*.5+.5+q.standard_normal(n2)*.042,0,1)*(table.shape[1]-1)).astype(int)
        A=table[ti,ix];B=table[ti-1,ix]
        X[body]=A[:,0]+q.standard_normal(n2)*5.
        Y[body]=np.minimum(9.,A[:,1]+q.standard_normal(n2)*5.)
        carry=q.uniform(.28,.62,n2)
        vx[body]=(A[:,0]-B[:,0])/.014*carry+q.standard_normal(n2)*32
        vy[body]=(A[:,1]-B[:,1])/.014*carry+q.standard_normal(n2)*55.-21.
        # Kinematic handoff to a tilted, rotating spiral. At the handoff both
        # trajectories have zero blend derivative.
        self.birth=birth
        self.x=X;self.y=Y
        self.vx=vx;self.vy=vy
        self.launch=np.where(late,.99,np.where(early,1.09,1.36))+q.uniform(.0,.54,n)
        self.ring=np.where(late,1.14,np.where(early,.93,.90))+.29*jet+q.standard_normal(n)*.057
        self.theta=np.where(late,.63,np.where(early,1.47,2.01+(.67*(birth-2.8))))+angle*.061+q.standard_normal(n)*.053
        self.speed=np.where(late,1.62,np.where(early,.97,1.33))+.23*jet+q.standard_normal(n)*.043
        self.join=np.where(late,6.39,5.15)+.42*jet+.11*q.standard_normal(n)
        self.land=np.where(late,8.37,7.57)+.48*jet+.21*q.standard_normal(n)
        self.u,self.v,self.dz=g.sample(n)
        self.thetaEnd=np.arctan2(self.v,self.u)
        self.rEnd=np.hypot(self.u,self.v)
        targetSpin=3.85*(ss(3.27,8.46,self.land)-1.)+(self.land-9.71)*.151
        count=np.round((self.theta+(self.land-birth)*self.speed-self.thetaEnd-targetSpin)/tau)
        self.thetaEnd+=count*tau
        self.r=q.uniform(1.05,1.88,n)
        self.power=q.power(.48,n)
        self.freq=q.uniform(1.78,6.1,n)
        self.phase=q.uniform(0.,tau,n)
        self.trail=np.clip(q.exponential(.019,n),.008,.107)
        self.hero=q.random(n)<.0041
        self.trail[self.hero]*=2.1
        self.r[self.hero]*=1.63
        self.power[self.hero]=q.uniform(.67,1.23,self.hero.sum())
        self.kick=q.random(n)*.5+.66
        self.tint=blend((97,200,255),(254,177,91),sat(q.power(1.49,n)*1.24-.01))
        self.bright=np.flatnonzero(self.hero)
        for key,val in vars(self).copy().items():
            if isinstance(val,np.ndarray) and val.dtype==np.float64:setattr(self,key,val.astype('f4'))
    def locate(self,t):
        age=np.maximum(0.,t-self.birth)
        ballistic_x=self.x+self.vx*age+pan(t)
        ballistic_y=self.y+self.vy*age+118.*age*age+tide(t)
        take=ss(.129,self.launch,age)
        merge=ss(self.join,self.land,t)
        x,y,R,phi,M=galaxy_view(t)
        spin=3.85*(ss(3.27,8.46,t)-1.)+(t-9.71)*.151
        tilt=.401+.121*(1.-ss(5.13,8.9,t))
        angle=(self.theta+age*self.speed)*(1.-merge)+(self.thetaEnd+spin)*merge
        rad=(self.ring*(1.-merge)+self.rEnd*merge)*R
        U=np.cos(angle)*rad
        V=np.sin(angle)*rad*(tilt+.112*(1.-merge))+self.dz*R
        targetX=x+U*np.cos(phi)-V*np.sin(phi)
        targetY=y+U*np.sin(phi)+V*np.cos(phi)
        X=ballistic_x+(targetX-ballistic_x)*take
        Y=ballistic_y+(targetY-ballistic_y)*take
        return X.astype('f4'),Y.astype('f4')
    def render(self,im,t):
        if t<1.1:return
        age=t-self.birth
        X,Y=self.locate(t);ox,oy=self.locate(t-.037)
        rate=self.trail/.037
        ox=X+(ox-X)*rate;oy=Y+(oy-Y)*rate
        twinkle=.37+.63*(.5+.5*np.sin(self.phase+self.freq*t))**2
        ignite=ss(.055,.89,age)
        tint=blend((87,208,250),self.tint,ignite)
        fade=ss(8.41,6.24,t)
        intensity=self.power*twinkle*self.kick*ss(-.01,.09,age)*(.36+.37*ignite)*(.16+.92*fade)
        intensity*=ss(tide(t)+38,tide(t)-9,Y)
        intensity[self.hero]*=1.85
        surface=np.zeros_like(im)
        trailing(surface,X,Y,ox,oy,intensity,tint,self.r,self.phase)
        for i in self.bright:
            if intensity[i]>.1:flare(surface,X[i],Y[i],intensity[i]*.86*ss(.1,.69,intensity[i]),tint[i],12.+intensity[i]*13.)
        # Accumulation of scattered light from unresolved particles
        im+=surface+glow(surface,8.)*.79+glow(surface,27.)*.34
