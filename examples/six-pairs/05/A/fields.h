// Wind has two components: advection of the bulk dunes and finer saltation.
#pragma once
#include "common.h"
namespace Dunes {
struct DuneState {float travel,fold,high,travel2,high2;} wind;
void setup(){
    float r=step(.34f,7.61f,tm),h=step(.64f,7.15f,tm);
    wind={2.35f*tm+37.2f*r,.83f*tm+12*r,19.4f*(1-.928f*h),-38.f+step(1.34f,7.52f,tm)*96,18.11f*(1-.945f*step(2.88f,7.64f,tm))};
}
inline float peak(float x){
    float a=x-wind.fold;
    return 40.15f+3.14f*sinf(.118f*a-.33f)+3.78f*sinf(.064f*a+.981f)+.11f*a+noise(.34f*a,2)*.197f;
}
inline float high(float x){
    float b=x-wind.travel;
    return wind.high*bell((b-11.23f)/29.5f)*(1+.044f*sinf(b*.206f)+.014f*noise(b*.26f,67));
}
inline float profile(float z,float back,float front,float sharp=0.01f){
    float q=(z>0?z/front:-z/back);
    float w=sqrtf(q*q+sharp*sharp)-sharp;
    return sq(sat(1-.57f*w-.36f*w*w));
}
inline float height(float x,float z){
    float far=step(45,10,z);
    float v=noise(.114f*x,.114f*z);
    float shift=.78f*tm;
    float ground=.82f+.59f*noise(.071f*x+.6f,.071f*z)+.14f*noise(.23f*x,.23f*z)+.045f*noise(.58f*x,.58f*z);
    float xm=x-shift*.264f;
    ground+=.56f*sinf(.165f*z+.123f*x+.7f*noise(.063f*x,.072f*z))+.21f*v;
    if(z<42){
        float mask=step(8.8f,18.32f,abs(x-1.93f))*(1-.2f*far);
        ground+=mask*(2.32f+3.73f*noise(.031f*x,.031f*z));
    }
    // Sand in the courtyards subsides later than the outer ridge.
    float cover=step(-7.f,21.f,x-wind.travel2+7.69f*sinf(z*.12f)+4.21f*noise(x*.108f,z*.063f));
    float lower=wind.high2*bell((z-6.f+.22f*x)/22.f)*(1.01f+.04f*cover)*(.16f+.87f*cover);
    lower*=step(7.55f,4.58f,tm-.038f*x+.016f*z);
    float highridge=high(x)*profile(z-peak(x),28.5f,23.3f,.003f);
    // Subordinate dunes have their own curved, asymmetric crests.
    float left=-.48f*xm+26.57f+2.7f*sinf(xm*.183f+.947f);
    float right=.37f*xm+30.82f+2.24f*cosf(xm*.239f+1.62f);
    float lining=step(46,24,z);
    float banks=(.83f+6.65f*step(4.f,-18.f,x+.72f*shift))*profile(z-left,21.35f,10.63f)
                +(1.36f+6.78f*step(-2.15f,15.74f,x-.35f*shift))*profile(z-right,13.42f,15.5f);
    float broad=1.19f*profile(z-(36.1f-.21f*x+2.69f*sinf(xm*.2f)),8.13f,5.3f);
    float near=.18f*xm+49.79f-1.67f*sinf(xm*.295f+.42f);
    float elbow=(.82f+3.86f*step(-6,9,xm+1))*profile(z-near,8.1f,7.54f);
    float lip=(1.45f+4.06f*step(10,-13,xm))*profile(z-54.99f-.53f*xm-2.03f*sinf(xm*.243f),8.7f,8.14f);
    float near0=3.78f*profile(z-71.65f+.285f*xm-2.18f*sinf(.225f*xm),10.42f,10.1f)*(.81f-.41f*sinf(.147f*xm+1.56f));
    float near1=1.65f*profile(z-78.73f-.258f*xm-1.64f*sinf(.344f*xm-.5f),8.7f,6.6f);
    float rests=step(-12,-40,z)*(4.67f+3.91f*noise(x*.031f,z*.036f));
    return ground+lower+highridge+banks+broad+elbow+lip+near0+near1+rests;
}
}
struct Surface{
    V p,n;
};
int W=1200,S=2400;
struct Pixel {
    float inv;
    V n;
    Paint p;
};
vector<Pixel> surface;
vector<V> frame;
vector<float> shadow;
V lr=unit(cross(-sun,Y)),lu=cross(lr,-sun);
constexpr float shlen=147;
V lamp(V x){
    V a=x-V{0,6,9};
    return {(dot(a,lr)/shlen+.5f)*S,(dot(a,lu)/shlen+.5f)*S,dot(a,sun)+180.f};
}
struct Plane {
    float x,y,z;
};
inline V projectPixel(V a){
    V q=cam.project(a);
    return {q.x*W,q.y*W,1.f/q.z};
}
// Separate template instances keep the shadow pass lean.
template<bool depthOnly,bool soft>
void raster(V a,V b,V c,Paint paint,V n,V nb={},V nc={}){
    const int side=depthOnly?S:W;
    if(!depthOnly&&(a.z<0||b.z<0||c.z<0||a.z>2||b.z>2||c.z>2))return;
    int i0=max(0,(int)ceilf(min(a.x,min(b.x,c.x))-.5f));
    int i1=min(side-1,(int)floorf(max(a.x,max(b.x,c.x))-.5f));
    if(i1<i0)return;
    int j0=max(0,(int)ceilf(min(a.y,min(b.y,c.y))-.5f));
    int j1=min(side-1,(int)floorf(max(a.y,max(b.y,c.y))-.5f));
    if(j1<j0)return;
    V f=b-a,g=c-a;
    float det=f.x*g.y-f.y*g.x;
    if(fabsf(det)<1.e-7f)return;
    float uX=g.y/det,uY=-g.x/det,vX=-f.y/det,vY=f.x/det;
    float sx=i0+.5f-a.x;
    for(int j=j0;j<=j1;j++){
        float y=j+.5f-a.y;
        float u0=sx*uX+y*uY,v0=sx*vX+y*vY;
        int start=j*side+i0;
        for(int k=0;k<=i1-i0;k++){
            float u=u0+k*uX,v=v0+k*vX;
            if(u<-.000007f||v<-.000007f||u+v>1.000007f)continue;
            float inv=a.z+u*f.z+v*g.z;
            if constexpr(depthOnly){
                float &val=shadow[start+k];
                val=max(val,inv);
            } else {
                Pixel &p=surface[start+k];
                if(inv<=p.inv)continue;
                p.inv=inv;p.p=paint;
                if constexpr(soft)p.n=n+(nb-n)*u+(nc-n)*v;
                else p.n=n;
            }
        }
    }
}
inline void draw(V a,V b,V c,Paint paint,V n,bool casts=true){
    if(casts)raster<true,false>(lamp(a),lamp(b),lamp(c),paint,n);
    raster<false,false>(projectPixel(a),projectPixel(b),projectPixel(c),paint,n);
}
void terrain(){
    float edge=70.f;
    int nx=617,nz=715;
    float dx=2*edge/(nx-1);
    vector<Surface> g(nx*nz);
    for(int j=0;j<nz;j++)for(int i=0;i<nx;i++){
        float x=-edge+i*dx,z=-65+j*dx;
        g[j*nx+i].p={x,Dunes::height(x,z),z};
    }
    for(int j=1;j<nz-1;j++)for(int i=1;i<nx-1;i++){
        Surface* a=&g[j*nx+i];a->n=unit({a[-1].p.y-a[1].p.y,2*dx,a[-nx].p.y-a[nx].p.y});
    }
    struct Point {V v,l;};
    vector<Point> t(g.size());
    for(size_t i=0;i<g.size();i++)t[i]={projectPixel(g[i].p),lamp(g[i].p)};
    auto patch=[&](int i,int j,int k){
        raster<true,false>(t[i].l,t[j].l,t[k].l,SAND,{});
        raster<false,true>(t[i].v,t[j].v,t[k].v,SAND,g[i].n,g[j].n,g[k].n);
    };
    for(int j=1;j<nz-2;j++)for(int i=1;i<nx-2;i++){
        int k=j*nx+i;
        if(g[k].p.z>cam.pos.z+4)continue;
        patch(k,k+nx,k+1);patch(k+nx+1,k+1,k+nx);
    }
}
void desert(){
    constexpr int nx=498,nz=224;
    constexpr float dx=.86f;
    vector<Surface> g(nx*nz);
    for(int j=0;j<nz;j++)for(int i=0;i<nx;i++){
        float x=(i-nx/2)*dx,z=-244+j*dx;
        float r=.23f*x-.87f*z;
        float f=fBm(.015f*x-13.7f,.015f*z);
        float q=step(-56,-138,z);
        float mass=step(12,80,fabsf(x+.104f*z))+step(-144,-198,z);
        float theta=step(.21f,.68f,f+.29f*mass);
        float h=1.1f+q*12.79f+mass*10.6f+f*6.62f+theta*(6.31f+11.63f*mass)
             +noise(.32f*x,.05f*z)*(1.32f+1.55f*mass)+noise(.51f*x,.31f*z)*.82f;
        h*=step(-48,-79,z)*(1-.42f*bell((x-.225f*z)/22.f));
        g[j*nx+i].p={x,h,z};
    }
    for(int j=0;j<nz-1;j++)for(int i=0;i<nx-1;i++){
        Surface *p=&g[j*nx+i];
        tri(p->p,p[nx].p,p[1].p,MESA);tri(p[nx+1].p,p[1].p,p[nx].p,MESA);
    }
}
void geometry(){
    fill(shadow.begin(),shadow.end(),0.f);
    fill(surface.begin(),surface.end(),Pixel{});
    terrain();
    for(const auto& f:city)draw(f.a,f.b,f.c,f.mat,f.n,f.mat.m!=MESA);
}
inline float visibility(V x,float lambert){
    V p=lamp(x);
    int i=(int)p.x,j=(int)p.y;
    if(i<2||j<2||i>=S-2||j>=S-2)return 1;
    float f=shlen/S;
    float q=p.z+f*min(3.2f,.48f+1.02f*(1-lambert)/(.18f+max(.0f,lambert)));
    const float* r=shadow.data()+j*S+i;
    float a=frac(p.x),b=frac(p.y);
    float s0=(1-a)*(r[-S-1]<q)+(r[-S]<q)+a*(r[-S+1]<q);
    float s1=(1-a)*(r[-1]<q)+(r[0]<q)+a*(r[1]<q);
    float s2=(1-a)*(r[S-1]<q)+(r[S]<q)+a*(r[S+1]<q);
    return .25f*((1-b)*s0+s1+b*s2);
}
