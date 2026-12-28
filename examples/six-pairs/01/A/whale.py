"""Humpback geometry, local painted skin and CPU triangle shading."""
from util import *

def profile(s):
    # Sections from the rostrum to the peduncle
    upper=curve(s,(0,.024),(.002,.035),(.018,.044),(.06,.057),(.135,.069),(.2,.089),(.235,.099),(.3,.11),(.38,.112),(.48,.101),(.58,.077),(.65,.055),(.77,.026),(.90,.012),(.96,.001))
    lower=curve(s,(0,.024),(.001,.001),(.008,-.025),(.033,-.060),(.086,-.098),(.18,-.128),(.266,-.132),(.35,-.123),(.47,-.097),(.57,-.075),(.68,-.048),(.8,-.03),(.89,-.013),(.96,-.001))
    width=curve(s,(0,.001),(.004,.032),(.02,.06),(.065,.086),(.12,.103),(.22,.116),(.30,.12),(.39,.113),(.55,.076),(.68,.044),(.79,.022),(.86,.019),(.92,.03),(.96,.001))
    return upper,lower,width
def anatomy(s,a):
    # Angle about long axis from visible flank toward dorsal ridge
    up,low,w=profile(s)
    x=np.arcsin(np.sin(a))
    mid=(up+low)*.5
    rad=(up-low)*.5
    mouth=curve(s,(0,.023),(.014,.016),(.058,.008),(.11,.002),(.201,-.021),(.24,-.025),(.277,-.018),(.3,-.016))
    lip=np.arcsin(np.clip((mouth-mid)/(rad+.00001),-.99,.99))
    crease=(x-lip)
    side=ss(.3,.255,s)
    return x,mid,rad,w,crease,side,lip

def make_body(m=351,n=252):
    u,v=np.linspace(0,1,m)[:,None],np.linspace(0,1,n)[None,:]
    s=.96*(.68*u+.32*(1-np.cos(pi*u))*.5)
    a=(v-.5)*tau
    x,mid,rad,w,crease,side,lip=anatomy(s,a)
    throat=ss(-.048,-.124,crease)*ss(.56,.29,s)
    pleat=(1.57+x)/(1.6+lip*.72)*30.0*pi
    ridge=(.00097*np.cos(pleat)+.00039*np.cos(pleat*2.))*throat
    ridge-=.0043*np.exp(-np.square(crease/.048))*side
    ridge+=.0024*np.exp(-np.square((crease+.068)/.051))*side
    y=mid+(rad+ridge)*np.sin(a)
    z=(w+ridge)*np.cos(a)
    # low, raked dorsal hump, and the keels of the tail stock
    dorsal=curve(s,(.543,0),(.61,.004),(.655,.016),(.686,.036),(.701,.041),(.71,.037),(.712,.017),(.721,.003),(.78,0))
    y+=(dorsal*np.exp(-np.square((x-1.571)/.196))+.0042*ss(.54,.76,s)*ss(.94,.85,s)*np.power(np.abs(np.sin(a)),18))*np.sign(np.sin(a))*(x>0)
    z*=1.-.1*ss(.56,.76,s)*np.sin(a)**2
    # Rounded, offset knobs on the head
    spots=[]
    for j in range(11):
        b=.016+j*.0185
        spots+=[(b,.72+.13*np.cos(j*1.9),.0033),(b+.005,1.57,.004)]
    for j in range(12):
        b=.012+j*.017
        spots+=[(b,float(anatomy(b,0)[-1])-.142+.042*np.sin(4*j),.0037)]
    for b,c,size in spots:
        q=((s-b)/(size*1.4))**2+((x-c)/(.052 if b>.08 else .087))**2
        r=np.exp(-q)*size
        y+=r*np.sin(a);z+=r*np.cos(a)
    return vec(s,y,z),vec(u,v,0)[...,:2],spots

def body_texture(spots):
    h,w=1600,2480
    i,j=grid(w,h)
    u=j/(h-1)
    s=(.96*(.68*u+.32*(1-np.cos(pi*u))*.5)).astype('f4')
    a=(i/(w-1)-.5)*tau
    x,mid,rad,wd,crease,side,lip=[np.asarray(b,'f4') for b in anatomy(s,a)]
    r=rng(516)
    mott=fb((h,w),12,19,r,7,.66)
    streaks=fb((h,w),106,21,r,5,.63)
    fine=fb((h,w),340,320,r,3,.62)
    mist=fb((h,w),21,26,r,6,.61)
    col=blend((13,28,53),(48,89,113),sat(.51+.15*mott+.053*streaks-.23*np.sin(x)))
    patch=ss(.7,1.55,mist+.21*fine)*.36
    col=blend(col,(77,138,149),patch)
    # throat and white ventral patches
    boundary=curve(s,(0,-.33),(.08,-.33),(.189,-.44),(.269,-.51),(.326,-.65),(.39,-.53),(.46,-.68),(.61,-.84),(.72,-.89),(.83,-1.46),(.98,-1.6)).astype('f4')
    boundary=boundary*.8+np.minimum(boundary,lip-.17)*.2
    belly=ss(.026,-.042,x-boundary+.084*mott+.019*fine+.026*mist)
    pleat=(1.57+x)/(1.6+lip*.72)*30*pi
    b=ss(-.031,-.11,crease)*ss(.551,.344,s)
    bands=(np.power((np.cos(pleat)+1.)*.5,4.)*.39+.095*np.cos(pleat+.6))*b
    skin=blend((90,159,177),(206,228,215),sat(.68+.12*mist+.023*fine-.13*streaks))
    col=blend(col,skin,belly)
    col*=1.-bands[...,None]
    # Distinct raised ridge of the lip and long gape
    col=blend(col,(155,193,192),np.exp(-np.square((crease+.064)/.024))*side*.67)
    col=blend(col,(5,10,27),np.exp(-np.power(crease/.046,2))*side*.94)
    for b,c,sz in spots:
        iy=np.where(np.abs(s[:,0]-b)<sz*3.3)[0]
        ix=np.where(np.abs(x[0,:]-c)<.36)[0]
        a=np.ix_(iy,ix)
        xx=x[0,ix]-c
        yy=s[iy]-b
        q=(yy/(sz*1.4))**2+(xx/(.058 if b>.08 else .087))**2
        col[a]=blend(col[a],(138,181,178),np.exp(-q)*.69)
        col[a]=blend(col[a],(25,36,58),np.exp(-q*8)*.85)
    # Blunt scars, pinpricks and freckles
    d=np.clip(1.6*(np.abs(fine)-1.52)+.52*streaks+.24*mist-.18,0.,1.)*.39
    col=blend(col,(172,208,202),d)
    for _ in range(215):
        k=int(r.uniform(40,h-230));j=int(r.uniform(w*.18,w*.82))
        a=r.uniform(-.41,.41);l=int(r.exponential(12)+2)
        cv2.line(col,(j,k),(j+round(a*l),k+l),tuple(map(float,col[k,j]*r.uniform(.62,1.66))),int(r.choice([1,1,1,2,3])))
    # Orbital swelling, lid, amber iris and sky catchlight
    eye_y=-.084
    es=(s-.278)*1.23
    ea=(x-eye_y)*.137
    rr=np.sqrt((es/.0145)**2+((ea+.15*es)/.0095)**2)
    col=blend(col,(8,24,42),np.exp(-rr*rr*.42)*.84)
    col=blend(col,(165,188,176),.57*np.exp(-((rr-1.002)/.144)**2))
    col=blend(col,(3,7,18),ss(.92,.68,rr))
    iris=np.sqrt((es-.0006)**2+(ea-.0002)**2)
    col=blend(col,(209,158,80),.97*np.exp(-((iris-.0049)/.0017)**2))
    gl=np.exp(-((es-.0022)**2+(ea-.0027)**2)/.000004)
    col+=gl[...,None]*np.array([304,346,369],np.float32)
    return np.ascontiguousarray(col.transpose(1,0,2))

def make_fin(sign,m=141,n=60):
    # Origin and sweep of the pectoral bones in fluid coordinates
    u=np.linspace(0,1,m)[:,None]; v=np.linspace(0,1,n)[None,:]
    a=(v-.5)*tau
    chord=curve(u,(0,.014),(.12,.045),(.29,.043),(.54,.037),(.74,.025),(.94,.012),(1,0))
    thickness=curve(u,(0,.01),(.13,.022),(.6,.011),(.9,.006),(1,.00001))
    scallop=np.sin(2*pi*(u*8+3*u*u))
    lead=(1+(.046+.05*u)*scallop*ss(.15,.32,u))*chord
    sideways=np.where(np.sin(a)>0,lead,chord)*np.sin(a)
    return vec(u,sideways,thickness*np.cos(a)),vec(u,v,0)[...,:2]

def fin_texture(tail=False):
    h,w=608,448
    i,j=grid(w,h)
    u=j/(h-1); a=(i/(w-1)-.5)*tau
    m=fb((h,w),7,15,171,7,.64)
    cl=fb((h,w),18,51,22,6,.61)
    f=fb((h,w),71,144,55,4,.58)
    col=blend((15,36,61),(71,117,132),sat(.38+.16*m+.095*cl+.065*f))
    white=blend((113,161,175),(218,237,214),sat(.58+.12*cl+.063*f))
    if tail:
        marks=ss(.57,.67,-np.cos(a)+m*.14+cl*.046+f*.038-.53*ss(.44,.93,u))
        marks+=ss(.972,1,np.sin(a)+m*.033)*.55
    else:
        marks=ss(.1,.25,.43*u+np.sin(a)*.48-np.cos(a)*.333+.178*m+.056*cl+.055*f)*ss(.077,.229,u)
        marks+=ss(.775,.995,np.sin(a)+.073*m)*ss(.109,.21,u)*.85
    col=blend(col,white,sat(marks))
    col=blend(col,(175,203,192),sat(1.3*(f+.33*m-1.62))*.53)
    return np.ascontiguousarray(col.transpose(1,0,2))

def make_fluke(sign,m=150,n=56):
    u=np.linspace(0,1,m)[:,None]; v=np.linspace(0,1,n)[None,:]
    a=(v-.5)*tau
    front=curve(u,(0,.838),(.22,.848),(.5,.877),(.84,.932),(.965,.973),(1.,.994))
    back=curve(u,(0,.95),(.075,.984),(.16,.993),(.41,.988),(.72,.977),(.92,.99),(1.,.994))
    back+=.0023*np.cos(121*u)*np.sin(pi*u)**.58
    s=(back+front)*.5-(back-front)*.5*np.sin(a)
    y=curve(u,(0,.002),(.26,.013),(.57,.012),(.9,-.003),(1.,-.009))
    y=y+np.cos(a)*.017*(1-u)**.64
    z=sign*.185*u
    return vec(s,y,z),vec(u,v,0)[...,:2]

def position(t):
    dt=t-3.46
    x=638+121*dt+pan(t)
    height=519-153*dt*dt
    size=950+64*np.cos(dt*1.08)
    return x,tide(t)-height,size

class Skeleton:
    def __init__(self,t):
        self.t=t
        dt=t-3.46
        self.X,self.Y,self.size=position(t)
        q=np.minimum(np.linspace(-.10,1.15,1251),.881)
        main=-np.arctan(1.13*dt)-.015
        bend=np.deg2rad(32+37*np.exp(-dt*dt*.82))
        beat=np.deg2rad(39*np.sin((t-2.51)*2.7)-18*np.sin(t*4.62))*ss(.56,.96,q)
        angle=main+bend*(q-.38)+beat
        roll=np.deg2rad((-15-10*np.cos(1.82*dt)+9*np.sin(2.46*dt))*(1-ss(.48,.85,q))+(58+12*np.sin(t*2.7-.4))*ss(.48,.85,q))
        yaw=np.deg2rad(10.-13*dt*.63+9.*np.sin(t*2.4)*ss(.44,.94,q))
        up=vec(-np.sin(angle),np.cos(angle),0)
        fwd=vec(np.cos(angle)*np.cos(yaw),np.sin(angle)*np.cos(yaw),np.sin(yaw))
        near=np.cross(fwd,up)
        self.fwd=fwd
        self.up=up*np.cos(roll[:,None])+near*np.sin(roll[:,None])
        self.near=near*np.cos(roll[:,None])-up*np.sin(roll[:,None])
        self.origin=-np.cumsum(fwd,axis=0)*.001
        self.origin-=self.origin[484].copy()
    def basis(self,s):
        ids=(s+.10)*1000
        a=ids.astype(np.int32)
        b=(ids-a)[...,None]
        return [v[a]+b*(v[a+1]-v[a]) for v in (self.origin,self.fwd,self.up,self.near)]
    def bend(self,mesh):
        s,y,z=mesh.transpose(2,0,1)
        o,f,u,n=self.basis(s)
        return o+u*y[...,None]+n*z[...,None]
    def extend(self,p,sign):
        t=self.t
        m,q,w=p.transpose(2,0,1)
        o,f,u,n=self.basis(np.array(.355))
        root=o-.032*u+.088*n*sign
        sweep=.5+.12*np.sin(t*2.45+sign)+.17*sign
        angle=np.deg2rad(55+20*np.cos(1.65*t+sign*.37)+10*sign+6*np.sin(2.7*t+.2))
        # The tips lag the shoulder during a stroke.
        a=(angle-.33*m+.59*np.cos(2.3*t+sign)*m*m)[...,None]
        d0=sign*n*np.cos(a)-u*np.sin(a)
        d=unit(-sweep*f+np.sqrt(1-sweep*sweep)*d0)
        length=.337
        axis=unit(f-(d*f).sum(-1,keepdims=True)*d)
        normal=np.cross(d,axis)*sign
        twist=(.35*m-.15+.32*np.cos(3*t+sign))[...,None]
        chord=axis*np.cos(twist)+normal*np.sin(twist)
        thick=normal*np.cos(twist)-axis*np.sin(twist)
        bone=np.cumsum(d,axis=0)*(length/(len(d)-1))
        return root+bone+chord*q[...,None]+thick*w[...,None]
    def project(self,p):
        k=self.size/(1.-p[...,2]*.43)
        return vec(self.X+p[...,0]*k,self.Y-p[...,1]*k,p[...,2]*self.size)

@njit(cache=True)
def drawmesh(p,uv,shade,texture,buf,dep,scale,x0,y0):
    h,w=dep.shape
    m,n,_=p.shape
    th,tw,_=texture.shape
    for i in range(m-1):
        for j in range(n-1):
            for k in range(2):
                a=i+k; b=j+k
                X=p[a,b,0]*scale-x0-.5;Y=p[a,b,1]*scale-y0-.5
                x1=p[i+1,j,0]*scale-x0-.5;y1=p[i+1,j,1]*scale-y0-.5
                x2=p[i,j+1,0]*scale-x0-.5;y2=p[i,j+1,1]*scale-y0-.5
                xlo=max(0,math.ceil(min(X,x1,x2)));xhi=min(w-1,math.floor(max(X,x1,x2)))
                ylo=max(0,math.ceil(min(Y,y1,y2)));yhi=min(h-1,math.floor(max(Y,y1,y2)))
                if xlo>xhi or ylo>yhi:continue
                dx1=x1-X;dy1=y1-Y;dx2=x2-X;dy2=y2-Y
                D=dx1*dy2-dx2*dy1
                if abs(D)<1e-8:continue
                inv=1./D
                for y in range(ylo,yhi+1):
                    for x in range(xlo,xhi+1):
                        B=((x-X)*dy2-(y-Y)*dx2)*inv
                        C=((y-Y)*dx1-(x-X)*dy1)*inv
                        A=1.-B-C
                        if min(A,B,C)<-1e-7:continue
                        z=p[a,b,2]*A+p[i+1,j,2]*B+p[i,j+1,2]*C
                        if z<dep[y,x]:continue
                        dep[y,x]=z
                        U=min(tw-1.0001,max(0.,(uv[a,b,0]*A+uv[i+1,j,0]*B+uv[i,j+1,0]*C)*(tw-1)))
                        V=min(th-1.0001,max(0.,(uv[a,b,1]*A+uv[i+1,j,1]*B+uv[i,j+1,1]*C)*(th-1)))
                        u=int(U);v=int(V)
                        s=U-u;t=V-v
                        for c in range(3):
                            diffuse=shade[a,b,c]*A+shade[i+1,j,c]*B+shade[i,j+1,c]*C
                            spec=shade[a,b,c+3]*A+shade[i+1,j,c+3]*B+shade[i,j+1,c+3]*C
                            albedo=((1-s)*texture[v,u,c]+s*texture[v,u+1,c])*(1-t)+((1-s)*texture[v+1,u,c]+s*texture[v+1,u+1,c])*t
                            buf[y,x,c]=albedo*diffuse+spec
def light(p,sg,t,name):
    ds,dv=np.gradient(p,axis=(0,1))
    normal=unit(np.cross(dv,ds))*sg
    view=unit([0,0,2.326]-p)
    NdotV=(normal*view).sum(-1,keepdims=True)
    normal*=np.where(NdotV<0,-1.,1.)
    facing=np.abs(NdotV)
    diff=np.array([.27,.32,.43])
    key=unit(np.array([-.68,1.,.16]))
    bounce=unit(np.array([.32,-1.,.35]))
    back=unit(np.array([.45,.68,-1.52]))
    def lit(d):
        return sat((d*normal).sum(-1,keepdims=True))
    def spec(d,power):
        return lit(unit(view+d))**power
    nkey=lit(key);nb=lit(bounce);nr=lit(back)
    diff=diff+nkey*[.89,.91,.78]+nb*[.225,.40,.39]+nr*[.99,.73,.64]
    rim=(1.-facing)**2.1
    gleam=nkey**1.6*[16,27,36]+spec(key,36)*[56,81,81]+spec(key,210)*[128,138,133]
    gleam+=nb**3*[3,13,22]+spec(bounce,76)*[14,51,56]
    gleam+=rim*(nkey*[200,248,238]+nr*[210,151,139]+nb*[36,160,190]+[10,15,24])
    gleam+=nr**2*[210,124,99]
    if name=='near':
        diff*=.87;gleam*=.92
    if name=='far':
        diff*=.53;gleam*=.48
    # Light bounced from the breakers, and glancing caustic bands
    q=p[...,0]*15+p[...,2]*17+np.sin(p[...,1]*48+t*3)*.31
    wave=.5+.5*np.sin(q*4.6+1.1*np.cos(q*1.76+p[...,1]*38-t*3)+t*5)
    gleam+=nb**3*(wave[...,None]**5)*[8,34,39]
    return np.ascontiguousarray(np.concatenate([diff,gleam],-1).astype('f4'))

class Whale:
    def __init__(self):
        body,uv,spots=make_body()
        ft=fin_texture();tt=fin_texture(True)
        self.parts=[('body',body,uv,body_texture(spots),1),
             ('near',*make_fin(1),ft,-1),('far',*make_fin(-1),ft,1),
             ('fluke',*make_fluke(1),tt,1),('fluke',*make_fluke(-1),tt,-1)]
    def render(self,t,scale=2.):
        sk=Skeleton(t)
        pieces=[]
        x0=y0=1200;x1=y1=0
        for name,q,uv,tex,sg in self.parts:
            if name in ('far','near'):p=sk.extend(q,1 if name=='near' else -1)
            else:p=sk.bend(q)
            projected=sk.project(p)
            x0=min(x0,projected[...,0].min());x1=max(x1,projected[...,0].max())
            y0=min(y0,projected[...,1].min());y1=max(y1,projected[...,1].max())
            pieces.append((p,projected,name,uv,tex,sg))
        x0=max(0,int(x0)-2);x1=min(1200,int(x1)+3)
        y0=max(0,int(y0)-2);y1=min(1200,int(y1)+3)
        h=y1-y0;w=x1-x0
        if min(w,h)<1:return None
        dep=np.full((int(h*scale),int(w*scale)),-9999.,np.float32)
        buf=np.zeros((*dep.shape,3),np.float32)
        for p,projected,name,uv,tex,sg in pieces:
            shade=light(p,sg,t,name)
            drawmesh(projected,uv,shade,tex,buf,dep,scale,x0*scale,y0*scale)
        a=cv2.resize((dep>-9000).astype('f4'),(w,h),interpolation=cv2.INTER_AREA)
        d=cv2.resize(np.maximum(dep,-700.),(w,h),interpolation=cv2.INTER_AREA)
        return x0,y0,cv2.resize(buf,(w,h),interpolation=cv2.INTER_AREA),a,d

if __name__=='__main__':
    import time
    t0=time.time()
    whale=Whale();print('mesh',time.time()-t0)
    for t in (3.46,2.67,2.,3.95,4.68,5.15,5.61):
        t0=time.time()
        im=np.zeros((1200,1200,3),np.float32)+[82,123,167]
        x,y,c,a,z=whale.render(t)
        b=im[y:y+len(c),x:x+c.shape[1]]
        b[:]=b*(1-a[...,None])+c
        im[int(tide(t)):]*=.24
        save('pose%.2f.png'%t,im)
        print(t,time.time()-t0)
