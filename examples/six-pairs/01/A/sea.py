"""A choppy deep-water spectrum with a perspective software scan converter."""
from util import *
from scipy.fft import irfft2

def smoothwave(n=896,L=730.):
    q=rng(868)
    x,z=np.meshgrid(np.fft.rfftfreq(n,L/n)*tau,np.fft.fftfreq(n,L/n)*tau)
    k=np.sqrt(x*x+z*z+.0000001)
    directional=np.abs(.955*z+.29*x)/k
    spectrum=np.exp(-(.037/k)**2)*k**-1.91*np.exp(-.235*k*k)*(.29+.71*directional**2.2)
    omega=np.sqrt(138*k)
    A=(q.standard_normal(k.shape)+1j*q.standard_normal(k.shape))*spectrum*(.23+.75*(z>-.19*x))
    B=(q.standard_normal(k.shape)+1j*q.standard_normal(k.shape))*spectrum*(.23+.75*(z<-.19*x))
    amp=2.62/np.std(irfft2(A+B))
    return (A*amp).astype('c8'),(B*amp).astype('c8'),(omega*1j).astype('c8'),n/L

@njit(cache=True)
def fields(w,L):
    n=w.shape[0]
    a=np.empty((n,n,4),np.float32)
    for j in range(n):
        f=(j+1)%n;r=(j-1)%n
        for i in range(n):
            b=(i+1)%n;c=(i-1)%n
            a[j,i,0]=w[j,i]
            a[j,i,1]=(w[j,b]-w[j,c])*L*.5
            a[j,i,2]=(w[f,i]-w[r,i])*L*.5
            a[j,i,3]=(4*w[j,i]-w[f,i]-w[r,i]-w[j,b]-w[j,c])*L*L
    return a
@njit(cache=True,inline='always')
def waveAt(a,x,z):
    n=a.shape[0];X=math.floor(x);Z=math.floor(z)
    u=x-X;v=z-Z
    i=X%n;j=Z%n;i2=(i+1)%n;j2=(j+1)%n
    res0=0.;res1=0.;res2=0.;res3=0.
    for k in range(4):
        A=((1-u)*a[j,i,k]+u*a[j,i2,k])*(1-v)+((1-u)*a[j2,i,k]+u*a[j2,i2,k])*v
        if k==0:res0=A
        if k==1:res1=A
        if k==2:res2=A
        if k==3:res3=A
    return res0,res1,res2,res3

@njit(cache=True,inline='always')
def satn(a):
    return min(1.,max(0.,a))
@njit(cache=True)
def ocean(canvas,sky,board,scale,H,pan,t,light,galaxy):
    hh,ww,_=canvas.shape
    cx=600.+pan
    h=int(H)
    moonx=246.+pan
    for i in range(ww):
        rx=(i-cx)/1020.
        prev=h
        pr=119.;pg=107.;pb=143.
        # Scan each water plane intersection from far to near.
        for k in range(1,int((hh-H+75)*1.7)):
            y=k/1.7
            ry=y/1020.
            z=141./ry
            x=rx*z
            mid=satn((y-6.)/123.)
            near=satn((y-93.)/224.)
            mist=math.exp(-y*.037)
            h0,sx,sz,cu=waveAt(board,x*scale,z*scale)
            h2,tx,tz,du=waveAt(board,scale*(z*2.3+x*.83+4*t),scale*(x*2.3-z*.83-3*t))
            ht=h0+.129*h2
            sx+=.16*(.3*tx+.94*tz)
            sz+=.27*(.94*tx-.3*tz)
            cu+=.13*du
            # Wakes and plankton over a submerged body.
            rip=0.;foam=0.;shine=0.
            if y>56. and y<421.:
                for a in range(3):
                    if a==0: ex=-76.;ez=1020.;age=t-.92;gain=1.04
                    elif a==1: ex=288.;ez=1020.;age=t-4.49;gain=1.23
                    else: ex=129.;ez=1030.;age=t-5.21;gain=.81
                    if age<-.95 or age>5.: continue
                    dx=x-ex;dz=z-ez
                    dist=math.sqrt(dx*dx+dz*dz)
                    d=dist-114.*age-24.+2.3*h0
                    if abs(d)<253.:
                        att=satn(1.-age*.212)*satn(age*4.+.79)*gain
                        halo=math.exp(-.00029*d*d)*att
                        rip+=(math.sin(.127*d)*2.2+3.2)*halo
                        peak=math.cos(.127*d)*.265*halo
                        sx+=peak*dx/(dist+.1)
                        sz+=peak*dz/(dist+.1)
                        foam+=halo*satn(.4+cu*4.+h2*.23)*.77
                        shine+=halo*.52
                    if age<2.6:
                        shine+=satn((age+.95)*1.7)*satn((2.6-age)/1.2)*math.exp(-dist*dist*.000049)*1.74
            # Enhanced crest normals
            sx*=.72+.26*mid+.22*satn(.22*ht)
            sz*=.73+.27*mid+.23*satn(.22*ht)
            # Direction reflected toward the sky
            vv=(rx*sx+ry+sz)/(1+sx*sx+sz*sz)
            rdiv=1./max(.3,1.-2*vv*sz)
            X=(rx-2*vv*sx)*rdiv*1020.+cx
            Y=(2*vv-ry)*rdiv*1020.
            sy=int(min(H-2,max(0.,H-abs(Y))))
            xx=int(min(1199.,max(0.,X)))
            fr=1./(1.+3.8*max(0.,vv))
            dry=(.23+.77*fr)*(.59-.18*near)*(.37+.63*satn(.6+Y*.010))
            wr=sky[sy,xx,0]*dry
            wg=sky[sy,xx,1]*dry
            wb=sky[sy,xx,2]*dry
            deep=.28+.72*satn(.38+.086*ht+.49*sz)
            blue=(1.-.57*near)
            # Fresnel, forward scattering and subsurface light
            red=2.+wr*.63+3.*deep
            green=7.+wg*.83+deep*20.*blue
            blue=19.+wb*.92+deep*25.*blue
            glint=0.
            if Y>145:
                spec=((X-moonx+15.)/110.)**2+((Y-493.)/98.)**2
                if spec<13:glint+=math.exp(-spec)*306.
            if galaxy>0:
                center=((X-608.)/184.)**2+((Y-438.)/155.)**2
                if center<12:glint+=math.exp(-center)*galaxy*157.
            glint*=.24+.81*mid
            focus=math.exp(-.000037*(i-moonx)**2)+galaxy*math.exp(-.000031*(i-616.)**2)
            glint*=(.97+.91*focus)
            red+=glint
            green+=glint*.914
            blue+=glint*.774
            # Fine crests, thin runnels and the luminous disturbance
            br=satn((ht-2.9)*.46)*satn((cu-.017)*9.)**2
            q=satn(satn(.21+cu*4.)*br+.91*foam)
            F=(.44+mid*.56)
            sea=shine*(.23+.77*satn(.2+sz*2.+.12*ht+cu*2.3))
            red+=F*(q*92.+sea*13.)
            green+=F*(q*125.+sea*112.)
            blue+=F*(q*140.+sea*109.)
            # Scattering from low clouds
            red+=(121.-red)*mist*.84
            green+=(115.-green)*mist*.84
            blue+=(152.-blue)*mist*.84
            level=int(H+y-ry*(ht+rip)*(1.2+5.3*satn((y-52)/183)))
            if level>=prev:
                r=1./(level-prev+1.)
                for l in range(max(prev,h),min(level+1,hh)):
                    b=(l-prev+1)*r
                    canvas[l,i,0]=pr+(red-pr)*b
                    canvas[l,i,1]=pg+(green-pg)*b
                    canvas[l,i,2]=pb+(blue-pb)*b
            prev=level
            pr=red;pg=green;pb=blue

class Ocean:
    def __init__(self):
        self.A,self.B,self.ang,self.scale=smoothwave()
    def render(self,canvas,t):
        r=np.exp(self.ang*t)
        board=fields(irfft2(self.A*r+self.B*r.conj(),workers=1),self.scale)
        sky=cv2.GaussianBlur(np.minimum(canvas,368.),(23,23),6.)
        ocean(canvas,sky,board,self.scale,horizon(t),pan(t),t,0.,ss(5.59,8.8,t))
        j=int(horizon(t));f=canvas[j:]
        soften=cv2.GaussianBlur(f,(7,3),1.04,sigmaY=.36)
        amount=(.13+.77*ss(220.,35.,np.arange(len(f),dtype="f4")))[:,None,None]
        f[:]+=(soften-f)*amount
if __name__=='__main__':
    import time
    from sky import Night
    night=Night();water=Ocean()
    for t in (.1,1.1,2.8,3.46,7.8):
        k=time.time()
        im=night.render(t)
        water.render(im,t)
        save('sea%.2f.png'%t,im)
        print(t,time.time()-k)
