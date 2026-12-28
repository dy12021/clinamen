"""Small CPU rasterizer, linear visibility, area-panel studio reflections, and glaze.
Pixel radiances are stored on an extended 0..255 photographic scale until compositing.
"""
import math
import numpy as np
from numba import njit
from math import sin,cos,sqrt
from motion import unit
@njit(cache=True,fastmath=True)
def screen(verts,cam,mirror,w,lightM):
    out=np.empty((len(verts),6),np.float32)
    cx,cy,cz,c,s,f=cam
    h=w*.5
    for i in range(len(verts)):
        x,y,z=verts[i,0],verts[i,1],verts[i,2]
        dx=x-cx;dy=y*mirror-cy;dz=z-cz
        d=-(s*dy+c*dz)
        k=f/d
        out[i,0]=(600+dx*k)*w/1200
        out[i,1]=(600-(c*dy-s*dz)*k)*w/1200
        out[i,2]=3100/d
        for j in range(3):
            out[i,3+j]=x*lightM[0,j]+y*lightM[1,j]+z*lightM[2,j]+lightM[3,j]
    return out
@njit(cache=True,fastmath=True)
def raster(xyz,faces,w,offset):
    z=np.zeros((w,w),np.float32)
    vis=w if offset==0 else 1
    idx=np.full((vis,vis),-1,np.int32)
    uv=np.empty((vis,vis,2),np.float32)
    for j in range(len(faces)):
        a=faces[j,0];b=faces[j,1];c=faces[j,2]
        ax=xyz[a,offset];ay=xyz[a,offset+1];az=xyz[a,offset+2]
        bx=xyz[b,offset];by=xyz[b,offset+1];bz=xyz[b,offset+2]
        cx=xyz[c,offset];cy=xyz[c,offset+1];cz=xyz[c,offset+2]
        x0=max(0,math.ceil(min(ax,bx,cx)));x1=min(w-1,math.floor(max(ax,bx,cx)))
        y0=max(0,math.ceil(min(ay,by,cy)));y1=min(w-1,math.floor(max(ay,by,cy)))
        if x0>x1 or y0>y1:continue
        dx=bx-ax;dy=by-ay;ex=cx-ax;ey=cy-ay
        det=dx*ey-dy*ex
        if abs(det)<1e-9:continue
        uq=ey/det;vq=-dy/det
        ur=-ex/det;vr=dx/det
        for y in range(y0,y1+1):
            m=ur*(y-ay)+(x0-ax)*uq
            n=vr*(y-ay)+(x0-ax)*vq
            for x in range(x0,x1+1):
                if m>=-1e-5 and n>=-1e-5 and m+n<=1.00001:
                    d=az+m*(bz-az)+n*(cz-az)
                    if d>z[y,x]:
                        z[y,x]=d
                        if offset==0:
                            idx[y,x]=j
                            uv[y,x,0]=m;uv[y,x,1]=n
                m+=uq;n+=vq
    return z,idx,uv
@njit(cache=True,inline='always')
def sat(x):return min(1.,max(0.,x))
@njit(cache=True,inline='always')
def sm(x):
    x=sat(x)
    return x*x*(3-2*x)
@njit(cache=True,inline='always')
def at(data,a,b,c,l,m,n,j):
    return data[a,j]*l+data[b,j]*m+data[c,j]*n
@njit(cache=True,inline='always')
def panel(u,v,halfwidth,halfheight,penumbra):
    return sm((halfwidth-abs(u))/penumbra+.5)*sm((halfheight-abs(v))/penumbra+.5)
@njit(cache=True,inline='always')
def sample(T,x,y):
    x=x*3-.5
    y=y*3-.5
    i=math.floor(x)
    j=min(T.shape[0]-2,max(0,math.floor(y)))
    xf=x-i;yf=sat(y-j)
    i=i%T.shape[1];k=(i+1)%T.shape[1]
    a=(1-xf)*(1-yf);b=xf*(1-yf);c=(1-xf)*yf;d=xf*yf
    r=a*T[j,i,0]+b*T[j,k,0]+c*T[j+1,i,0]+d*T[j+1,k,0]
    g=a*T[j,i,1]+b*T[j,k,1]+c*T[j+1,i,1]+d*T[j+1,k,1]
    v=a*T[j,i,2]+b*T[j,k,2]+c*T[j+1,i,2]+d*T[j+1,k,2]
    return r,g,v
@njit(cache=True,fastmath=True)
def shade(xyz,verts,faces,z,idx,uv,shadow,cam,mirror,tex1,tex2,tex3,tex4):
    w=len(z)
    out=np.zeros((w,w,3),np.float32)
    lightSize=len(shadow)
    cx,cy,cz,ct,st,fn=cam
    cy*=mirror
    for y in range(w):
        for x in range(w):
            j=idx[y,x]
            if j<0:continue
            a,b,c=faces[j,0],faces[j,1],faces[j,2]
            m=uv[y,x,0];n=uv[y,x,1]
            m=m*xyz[b,2]/z[y,x];n=n*xyz[c,2]/z[y,x]
            l=1.-m-n
            vx=cx-at(verts,a,b,c,l,m,n,0)
            vy=cy-at(verts,a,b,c,l,m,n,1)
            vz=cz-at(verts,a,b,c,l,m,n,2)
            inv=1./sqrt(vx*vx+vy*vy+vz*vz)
            vx*=inv;vy*=inv;vz*=inv
            nx=at(verts,a,b,c,l,m,n,3);ny=at(verts,a,b,c,l,m,n,4);nz=at(verts,a,b,c,l,m,n,5)
            inv=1./sqrt(nx*nx+ny*ny+nz*nz+1e-12)
            nx*=inv;ny*=inv;nz*=inv
            cosV=nx*vx+ny*vy+nz*vz
            if cosV<0:
                nx=-nx;ny=-ny;nz=-nz
                cosV=-cosV
            edge=(1.-cosV)**3
            k=-.566*nx+.707*ny+.424*nz
            rim=.73*nx+.1*ny-.675*nz
            bounce=-.27*nx-.89*ny-.2*nz
            ox=at(xyz,a,b,c,l,m,n,3)
            oy=at(xyz,a,b,c,l,m,n,4)
            oz=at(xyz,a,b,c,l,m,n,5)
            ix=int(ox+.5);iy=int(oy+.5)
            # A soft nine-tap visibility query.
            shade=1.
            if ix>=4 and ix<lightSize-4 and iy>=4 and iy<lightSize-4:
                dark=0.
                bias=1.7+4.1*(1-sat(k))
                for dy in (-3,0,3):
                    for dx in (-3,0,3):
                        dark+=sat((shadow[iy+dy,ix+dx]-oz-bias)*.072)
                shade=1.-.077*dark
            key=sat(k)*shade
            side=sat(rim)**2
            refl=sat(bounce)**2
            # Reflected studio panels and their opaque mullions.
            rx=2*cosV*nx-vx;ry=2*cosV*ny-vy;rz=2*cosV*nz-vz
            keyU=.691*rx+.723*rz
            keyV=ry-.241
            fkey=panel(keyU,keyV,.174,.405,.043)*sm((rz-rx)*1.2)
            fkey*=.12+.88*sm((abs(keyU-.044)-.011)/.014)
            strip=panel(.35*rx-.93675*rz,ry-.19,.056,.645,.052)*sm(rx*2.0)
            strip2=panel(.58*rx+.81462*rz,ry-.06,.028,.47,.033)*sm(rx*2.0)
            overhead=panel(rx+.07,rz+.24,.58,.201,.108)*sm(ry*2.)
            soft=sat(-.566*rx+.707*ry+.424*rz)
            spot=soft**73
            glint=sat(.763*rx+.415*ry-.492*rz)**125
            bloom=(soft**9*.11+sat(.831*rx+.427*ry+.355*rz)**24*.14)*shade
            spec=(fkey*.48+spot*.94)*shade+strip*.49+overhead*.31+strip2*.73+glint*.94
            spec*=1.+1.5*edge
            mat=int(verts[a,12]+.5)
            kind=int(verts[a,13]+.5)
            morph=verts[a,14]
            heat=verts[a,15]
            u=at(verts,a,b,c,l,m,n,6);v=at(verts,a,b,c,l,m,n,7)
            ta=at(verts,a,b,c,l,m,n,8);tb=at(verts,a,b,c,l,m,n,9)
            dist=at(verts,a,b,c,l,m,n,10)
            dist0=at(verts,a,b,c,l,m,n,11)
            ao=.93+.07*shade
            # Celadon, cobalt wash, exposed bisque, and metallic gold are independent BRDFs.
            r=238.;g=238.;b0=224.
            metal=0.
            if mat==0:
                if morph<.999:r,g,b0=sample(tex1,u,v)
            elif mat==1:
                if morph<.999:r,g,b0=sample(tex2,u,v)
                ao*=(.68+.29*sat(v/300.))*(1.-morph)+morph*.92
            elif mat==2:
                r=211.;g=202.;b0=177.
                spec*=.21
                ao*=.86
            elif mat==3:
                line=abs(u-24.)
                if line>16 or line<2.4:metal=1.
                elif line>12.6 or line<5.5:r=13.;g=42.;b0=99.
            elif mat==4 or mat==7:metal=1.
            elif mat==8:
                r=10.;g=28.;b0=55.
            elif mat==9:
                r=6.;g=100.;b0=144.
            elif mat==10:
                r=118.;g=229.;b0=255.
            if morph>.001:
                if kind==0:r2,g2,b2=sample(tex3,ta,tb)
                else:r2,g2,b2=sample(tex4,ta,tb)
                r+=(r2-r)*morph;g+=(g2-g)*morph;b0+=(b2-b0)*morph
                metal*=1-morph
                if mat==2 or mat==4:metal+=morph
            metal=max(metal,sm((r-b0-34)/42)*sat((r-71)/103))
            # The warm key, a cool side wash and a turquoise floor bounce.
            front=sat((.23*nx-.03*ny+.966*nz))*sat(cosV+.14)
            dr=.383+.12*ny+.64*key+.18*side+.034*refl+.251*front
            dg=.453+.105*ny+.614*key+.31*side+.112*refl+.226*front
            db=.536+.11*ny+.538*key+.43*side+.21*refl+.215*front
            if morph>.001:
                sc=morph*sat((b0-r)*.009)
                iri=.53+.47*sin((.53*nx+.42*ny-.11*nz)*8.3+ta*.007+tb*.008)
                dr+=morph*.106;dg+=morph*.101;db+=morph*.069
                g+=sc*iri*36
                b0+=sc*(1-iri)*33
                spec*=1-.47*morph
                bloom*=1-.63*morph
            r=r*dr*ao;g=g*dg*ao;b0=b0*db*ao
            # selectively exposed enamel seams. During fracture the seam heat travels upward.
            seam=morph*sm((.82-dist)/.74)
            metal=max(metal,seam*.87)
            if metal>.001:
                gold=.366+.49*key+.36*side+.16*ny+.26*edge+.24*sat(.41+ry)+.11*refl
                gold+=.19*sat(ry*.43+rx+.23)**4+.18*morph
                gold*=.94+.06*shade
                r+=(gold*257.-r)*metal
                g+=(gold*178.-g)*metal
                b0+=(gold*71.-b0)*metal
                spec*=1.+metal*.84
                bloom*=1.+metal*.7
            sheen=edge*(.36+.64*sat(ny+.6))
            r+=(spec*228+bloom*194)*(1.-metal*.035)+sheen*85
            g+=(spec*240+bloom*214)*(1.-metal*.112)+sheen*123
            b0+=(spec*249+bloom*236)*(1.-metal*.47)+sheen*156
            if heat>.0001:
                gap=dist0*(1.-morph)+dist*morph
                if mat>=7:gap=1.
                glow=heat*(.15+1.7/(1.+gap*gap*.29))
                r+=glow*306;g+=glow*186;b0+=glow*63
            out[y,x,0]=r;out[y,x,1]=g;out[y,x,2]=b0
    return out
def illum(size):
    d=unit(np.array([-.566,.707,.424]))
    u=unit(np.cross([0.,1.,0.],d))
    v=np.cross(d,u)
    m=np.column_stack([u*(size/1680),v*(size/1680),d])
    offset=np.array([size*.5,size*.5,1710])-np.array([0.,425.,0.])@m
    return np.vstack([m,offset]).astype('f')
@njit(cache=True,fastmath=True)
def integrate(img,idx,uv,faces,delta):
    # Each time sample covers a short interval. Integrate inside that interval
    # using the screen velocities of the three visible vertices, to prevent
    # discrete copies of a fast-moving gold rim in the middle of a wingbeat.
    w=len(img)
    out=np.zeros((w,w,4),np.float32)
    for y in range(w):
        for x in range(w):
            j=idx[y,x]
            if j<0:continue
            a,b,c=faces[j,0],faces[j,1],faces[j,2]
            m=uv[y,x,0];n=uv[y,x,1];l=1.-m-n
            vx=at(delta,a,b,c,l,m,n,0)
            vy=at(delta,a,b,c,l,m,n,1)
            span=max(abs(vx),abs(vy))
            if span<.72:
                for q in range(3):out[y,x,q]+=img[y,x,q]
                out[y,x,3]+=1.
                continue
            count=max(2,min(24,int(span*1.3+.9)))
            wt=1./count
            rr=img[y,x,0]*wt;gg=img[y,x,1]*wt;bb=img[y,x,2]*wt
            for k in range(count):
                t=(k+.5)*wt-.5
                sx=x+t*vx;sy=y+t*vy
                x0=math.floor(sx);y0=math.floor(sy)
                if x0<0 or x0>=w-1 or y0<0 or y0>=w-1:continue
                u=sx-x0;v=sy-y0
                for dy in range(2):
                    for dx in range(2):
                        s=(u if dx else 1.-u)*(v if dy else 1.-v)
                        out[y0+dy,x0+dx,0]+=s*rr
                        out[y0+dy,x0+dx,1]+=s*gg
                        out[y0+dy,x0+dx,2]+=s*bb
                        out[y0+dy,x0+dx,3]+=s*wt
    return out
class Lens:
    def __init__(self,tex,shsize=1536):
        self.tex=tex
        self.light=illum(shsize)
        self.shsize=shsize
    def view(self,verts,faces,camera,w=1200,reflection=True,delta=None):
        C,R,f=camera
        cam=np.r_[C,R[1,1],R[2,1],f].astype('f')
        xyz=screen(verts,cam,1,w,self.light)
        shadow,_,_=raster(xyz,faces,self.shsize,3)
        z,idx,uv=raster(xyz,faces,w,0)
        img=shade(xyz,verts,faces,z,idx,uv,shadow,cam,1,*self.tex)
        if delta is not None and len(delta)==len(verts):img=integrate(img,idx,uv,faces,delta)
        ref=None
        if reflection:
            rsize=680
            refl=screen(verts,cam,-1,rsize,self.light)
            rz,ri,ru=raster(refl,faces,rsize,0)
            ref=shade(refl,verts,faces,rz,ri,ru,shadow,cam,-1,*self.tex)
        return img,z,ref,shadow
if __name__=='__main__':
    import motion,paint,cv2,time,sys
    layer=Lens(paint.make())
    stage=motion.Stage()
    size=1700
    for i in sys.argv[1:]:
        f=int(i)
        start=time.time()
        v,t,p=stage.geometry(f)
        rgb,z,ref,sh=layer.view(v,t,motion.camera(f),size,False)
        rgb[z==0]=[11,36,39]
        a=cv2.resize(np.clip(rgb,0,255).astype('uint8'),(1200,1200),interpolation=cv2.INTER_AREA)
        cv2.imwrite(f'cache/view{f}.png',a[:,:,::-1])
        print(i,round(time.time()-start,3))
