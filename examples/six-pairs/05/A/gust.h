// Depth-aware dust advection. Each parcel starts at the old height of its
// own dune at birth. The grains therefore detach as a crest is carried away.
#pragma once
#include "light.h"
namespace Gust {
float storm(float time){
    return .115f+.81f*step(-.41f,1.83f,time)*step(6.92f,3.38f,time)+.10f*bell((time-7.6f)/.43f);
}
struct Plume{
    int m;
    vector<float> sum,z;
    float ratio;
    Plume(){
        m=min(W,720);sum.resize(m*m);z.resize(m*m);
        ratio=1.f*m/W;
        for(int j=0;j<m;j++)for(int i=0;i<m;i++){
            Pixel a=surface[int((i+.5f)/ratio)+W*int((j+.5f)/ratio)];
            z[i+m*j]=a.inv>0?1.f/a.inv:333;
        }
    }
    void add(V p,float r,float a,float tilt,float density){
        V q=cam.project(p);if(q.z<3.4f||density<.00001f)return;
        float x=q.x*m-.5f,y=q.y*m-.5f,scale=m*cam.f/q.z;
        float rx=min(143.f,r*scale),ry=min(78.f,r*a*scale);
        float ry0=ry+fabsf(tilt)*rx;
        int left=max(0,int(x-rx)),right=min(m-1,int(x+rx));
        int top=max(0,int(y-ry0)),bottom=min(m-1,int(y+ry0));
        if(right<=left||bottom<=top)return;
        float invx=1/(rx+.1f),invy=1/(ry+.1f);
        for(int j=top;j<=bottom;j++){
            int k=j*m;
            float a0=(j-y)*invy;
            float b0=tilt*invy;
            for(int i=left;i<=right;i++){
                float dx=i-x;
                float shape=1.f-sq(dx*invx)-sq(a0+b0*dx);
                if(shape>0){
                    float cover=sat(.5f+.58f*(z[k+i]-q.z)/r);
                    sum[i+k]+=sq(shape)*density*cover;
                }
            }
        }
    }
    float sample(float x,float y){
        x=clamp(x*m-.5f,0.f,m-1.001f);y=clamp(y*m-.5f,0.f,m-1.001f);
        int i=(int)x,j=(int)y;
        return mix(mix(sum[i+j*m],sum[i+1+j*m],x-i),mix(sum[i+(j+1)*m],sum[i+1+(j+1)*m],x-i),y-j);
    }
    void scatter(){
        float time=tm;
        float adv=-7.53f*tm;
        float scale=clamp((cam.pos.z-39)/cam.f,23.f,60.f);
        V emitter=cam.project(cam.pos+orb);
        for(int j=0;j<W;j++)for(int i=0;i<W;i++){
            float x=(i+.5f)/W,y=(j+.5f)/W;
            if(sample(x,y)<.00021f)continue;
            float a=(x-.5f)*scale+adv+cam.pos.x*.52f;
            float b=(.5f-y)*scale+cam.pos.y+cam.dir.y*scale;
            float flow=fBm(a*.27f,b*.48f-.36f*tm);
            float rolls=fBm(a*.73f-.17f*tm,b*1.38f+flow*.84f);
            float smoke=fBm(a*1.09f-.891f*tm,b*4.31f+rolls*.69f);
            float trace=fBm(a*3.3f-2.9f*tm,b*26.f+flow*1.97f+rolls);
            float intensity=sample(x+.003f*rolls,y+(.31f*flow+.079f*rolls+.031f*smoke)/scale);
            float rise=max(.006f,1+.47f*flow+.46f*rolls+.214f*smoke+.11f*trace);
            float density=intensity*rise*.817f;
            float tr=expf(-density);
            float toward=gauss((x-emitter.x)/.297f,(y-emitter.y)/.314f);
            float hot=gauss((x-emitter.x)/.152f,(y-emitter.y)/.152f);
            float loft=step(.94f,.32f,y);
            V light=mix(V{1.034f,.564f,.205f},V{1.29f,.789f,.364f},loft);
            light+=V{.338f,.291f,.179f}*(toward+.76f*hot);
            light*=1-.136f*step(.42f,2.22f,density)+.038f*rolls+.041f*trace;
            V &c=frame[i+j*W];
            c=mix(light,c,tr);
            c+=V{.094f,.038f,.011f}*(min(1.f,density)*step(.16f,.76f,trace));
        }
    }
};
// A streak is a blurred image of a grain during the shutter interval.
void mote(V p,V velocity,float radius,float alpha,V color){
    V q=cam.project(p);
    if(q.z<1.6f||q.x<-.04f||q.x>1.04f||q.y<-.04f||q.y>1.04f||alpha<.012f)return;
    float px=q.x*W-.5f,py=q.y*W-.5f;
    float scale=W*cam.f/q.z;
    float dx=dot(velocity,cam.right)*scale*.0067f,dy=-dot(velocity,cam.up)*scale*.0067f;
    float len=sqrtf(dx*dx+dy*dy+.0001f);
    float r=min(W*.0042f,sqrtf(.621f+sq(radius*scale)));
    float rx=len+r,ry=r;
    int l=max(0,int(px-rx)),h=min(W-1,int(px+rx));
    int t=max(0,int(py-r-fabsf(dy))),b=min(W-1,int(py+r+fabsf(dy)));
    float inv=1/(r*r),iz=1/q.z;
    dx/=len;dy/=len;
    float bright=alpha*min(1.f,1.7f*radius*scale/r);
    for(int j=t;j<=b;j++)for(int i=l;i<=h;i++){
        int k=i+j*W;
        if(surface[k].inv>iz)continue;
        float x=i-px,y=j-py;
        float w=1-sq((x*dx+y*dy)/rx)-sq(y*dx-x*dy)*inv;
        if(w>0)frame[k]=mix(frame[k],color,sat(w*w*bright));
    }
}
void wind(bool grains,Plume &pl){
    float t=tm;
    Dice seed(grains?451381u:73485u);
    auto stream=[&](int type,int count){
        for(int i=0;i<count;i++){
            float life=seed(.86f,1.91f);
            if(grains)life*=.83f;
            float phase=frac(t/life+seed());
            float age=phase*life;
            float birth=t-age;
            float heat=storm(birth);
            tm=birth;Dunes::setup();
            float rx=seed(),rz=seed(),rr=seed(),rv=seed(),rc=seed(),rq=seed(),rq2=seed();
            float x=rx*86-51,z=0;
            float launch=heat;
            float intensity=1,advection=1,radius=1,thickness=1;
            if(type==0){
                z=Dunes::peak(x)+(rz-.5f)*(grains?7.63f:4.93f);
                intensity=(.46f+1.27f*heat)*step(7.3f,4.7f,birth);
            } else if(type==1){
                z=2.7f+rz*19.1f;
                x=rx*69-40.1f;
                intensity=(.32f+.81f*step(.54f,2.53f,birth))*step(7.28f,5.18f,birth);
                radius=1.63f;
                launch*=1.31f;
            } else if(type==2){
                float a=x-.21f*birth;
                z=49.79f+.18f*a-1.67f*sinf(a*.295f+.42f)+2.29f*(rz-.5f);
                intensity=.214f+heat*.481f;
                radius=.77f;thickness=.69f;launch*=.65f;
            } else if(type==3){
                x=rx*59-33.21f;
                float a=x-.21f*birth;
                z=71.65f-.285f*a+2.18f*sinf(.225f*a)+1.175f*(rz-.5f);
                intensity=.29f*step(4.3f,2.73f,birth);
                radius=.58f;thickness=.52f;launch*=.46f;
            } else if(type==4){
                float a=x-.21f*birth;
                float zl=-.48f*a+26.57f+2.7f*sinf(a*.183f+.947f);
                float zr=.37f*a+30.82f+2.24f*cosf(a*.239f+1.62f);
                z=(a<0?zl:zr)+4.4f*(rz-.5f);
                intensity=.294f+.36f*heat;
                radius=.94f;thickness=.73f;launch*=.52f;
            } else {
                z=14.2f+7.8f*rz;
                x=rx*52.f-32.f;
                intensity=(.162f+.141f*heat)*step(1.77f,5.26f,birth);
                radius=1.28f;thickness=.74f;launch*=.63f;
            }
            float start=Dunes::height(x,z);
            if(type==5)start=max(start,2.57f);
            float force=.28f+.96f*heat;
            float vx=(7.42f+5.81f*rr)*(.81f+.43f*heat)*advection;
            float vz=(rc-.4f)*3.67f;
            float q=noise(.18f*x,.21f*z+birth*.63f);
            float up=(.83f+4.48f*rv+2.72f*q)*(.21f+.954f*launch);
            float curl=sinf(x*.48f+birth*2.3f+3.17f*phase+z*.191f);
            float lift=up*age-(1.45f+1.1f*rv)*age*age;
            float plume=step(.014f,.086f,phase)*step(1.f,.27f,phase);
            float fade=step(.006f,.071f,phase)*step(1.f,.59f,phase);
            float y=start+.14f+lift+(.33f+launch*.54f)*phase*curl;
            V pos{x+vx*age+.66f*phase*curl,y,z+vz*age};
            if(!grains){
                float r=radius*(.44f+1.73f*phase)*(.69f+rq2*.76f);
                float angle=.029f+.16f*(q+curl);
                float hu=(.25f+.35f*rq)*thickness;
                float d=.041f*intensity*fade*(1.31f-.61f*phase)*(.94f+.42f*q);
                pl.add(pos,r,hu,angle,d);
            }else{
                float alpha=.408f*intensity*fade*(.47f+.97f*rq);
                V velocity{vx,up-3.32f*age,vz};
                V light=mix(V{.557f,.211f,.063f},V{1.72f,1.169f,.542f},rq2);
                float r=.0062f+.021f*sq(rq2);
                mote(pos,velocity,r,alpha,light);
            }
        }
    };
    stream(0,grains?37300:12540);
    stream(1,grains?19400:9700);
    stream(2,grains?12400:5400);
    stream(3,grains?10200:4900);
    stream(4,grains?17400:9100);
    stream(5,grains?12600:5300);
    tm=t;Dunes::setup();
}
void skim(bool grains,Plume &pl){
    Dice d(grains?75092u:72642u);
    float power=storm(tm);
    for(int j=0;j<27;j++){
        float base=d(-42.f,32.f),z=d(41.f,82.f);
        if(j<10)z=d(24.f,41.f);
        float speed=d(4.42f,10.3f);
        float phase=frac((tm+d(0.f,4.7f))/d(2.17f,4.2f));
        float center=base+speed*phase*2.8f;
        float rate=d(.57f,1.47f);
        float opacity=step(.04f,.36f,phase)*step(.91f,.63f,phase);
        float f=sinf(1.3f*tm+j);
        for(int i=0;i<(grains?670:106);i++){
            float age=frac(d()+tm*rate);
            float rx=d(-.55f,.55f),rz=d(-1.3f,1.3f),r=d(),s=d();
            float x=center+(age-.5f)*12.6f+rx;
            float b=z+rz*(.34f+.6f*age)+.74f*sinf(.29f*x+tm*.8f+f)+2.33f*age;
            float alpha=opacity*step(0,.39f,age)*step(1,.51f,age)*(.24f+power);
            if(alpha<.0001f)continue;
            float y=Dunes::height(x,b)+.088f+(.07f+r*.41f)*(.55f+power)*sinf(age*PI);
            float tilt=.13f*(Dunes::height(x+1,b)-y);
            if(grains){
                mote({x,y,b},{10,tilt*28,2.4f},.005f+.009f*r,alpha*.396f,mix(V{.724f,.344f,.164f},V{1.51f,1.10f,.48f},s));
            }else{
                pl.add({x,y,b},.91f+.74f*s,.17f+r*.22f,tilt*5.f,.061f*alpha);
            }
        }
    }
}
void cascade(bool grains,Plume &pl){
    float fade=step(3.48f,5.24f,tm)*step(9.84f,6.26f,tm);
    if(fade<=0)return;
    Dice d(grains?13297u:7340u);
    for(int i=0;i<(grains?14600:2900);i++){
        float a=frac(d()+tm*d(.434f,.891f));
        float life=a*d(1.f,1.32f);
        float s=(i%2)?1.f:-1.f;
        float x=2.1f+s*(d(.17f,.99f)+5.9f+i%4*.62f);
        float z=4.94f;
        float y=8.66f;
        if(i%3==0){
            x=2.1f+s*11.22f+d(-1.94f,1.89f);
            y=(s<0?10.36f:11.76f);
            z=(s<0?23.54f:22.16f);
        }else if(i%3==1){
            x=2.1f+s*d(2.61f,4.33f);
            z=4.77f+8.89f*life;
            y=8.69f-5.43f*life;
        }
        float factor=d();float r=d();
        float graze=step(0,.21f,a)*step(1,.54f,a);
        x+=life*(.21f+1.41f*factor)*life;
        z+=d(.13f,.4f)+life*factor;
        y+=r*.18f;
        if(i%3!=1)y-=4.9f*life*life;
        if(grains)mote({x,y,z},{life*2,-9.8f*life,2},.004f+.017f*r,.49f*fade*graze,mix(V{1.49f,.899f,.318f},V{.75f,.351f,.146f},factor));
        else pl.add({x,y,z},.37f+.58f*life,.73f,-.37f,.049f*fade*graze);
    }
}
void airborne(){
    Dice seed(681362u);
    float heat=storm(tm-.35f);
    for(int i=0;i<6707;i++){
        float vx=seed(7.69f,16.2f);
        float x=frac(seed()+tm*vx/88.f)*88-44;
        float y=seed(1.93f,29.55f);
        float z=seed(20.f,87.f);
        float f=seed(),g=seed();
        float oscillation=z*.16f+tm*3.19f+x*.09f;
        V a{x,y+.64f*sinf(oscillation),z+.71f*cosf(.51f*oscillation)};
        float depth=dot(a-cam.pos,cam.dir);
        float scale=step(2.84f,15.4f,depth);
        float opacity=(.096f+.51f*heat)*step(33.4f,8.9f,y)*(.17f+.83f*scale);
        float radius=.0043f+.017f*sq(f)+.016f*(1-scale);
        V light=mix(V{.416f,.167f,.038f},V{1.932f,1.38f,.587f},g);
        mote(a,{vx,2.59f*cosf(oscillation),-.913f},radius,opacity,light);
    }
}
}
// A brief reflection from polished metal as the view crosses its specular lobe.
void glint(V world,float strength,float size){
    if(strength<.001f)return;
    V p=cam.project(world);
    float x=p.x*W-.5f,y=p.y*W-.5f;
    int width=int(W*size);
    for(int j=max(0,int(y)-width);j<=min(W-1,int(y)+width);j++)
    for(int i=max(0,int(x)-width);i<=min(W-1,int(x)+width);i++){
        float a=(i-x)/width,b=(j-y)/width;
        float u=.985f*a-.173f*b,v=.173f*a+.985f*b;
        float r2=u*u+v*v;
        if(r2>=1.f)continue;
        float sharp=expf(-r2*1531.f);
        float ray=gauss(u*2.1f,v*107.f)+.57f*gauss(u*121.f,v*4.1f);
        float scatter=expf(-r2*41.f);
        float halo=expf(-r2*8.f);
        frame[i+W*j]+=V{1.f,.77f,.401f}*strength*(1.52f*sharp+.395f*ray+.283f*scatter+.059f*halo);
    }
}
void gust(){
    Gust::Plume p;
    Gust::wind(false,p);Gust::skim(false,p);Gust::cascade(false,p);
    p.scatter();
    Gust::wind(true,p);Gust::skim(true,p);Gust::cascade(true,p);
    Gust::airborne();
    glint({-3.16f,23.42f,-5.49f},.831f*bell((tm-5.29f)/.163f),.054f);
    glint({2.1f,11.31f,-2.31f},.926f*bell((tm-8.97f)/.29f),.048f);
    glint({2.1f,30.41f,-8.9f},.551f*bell((tm-7.71f)/.23f),.035f);
}
