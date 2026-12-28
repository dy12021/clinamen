// A city in the dunes | Shared geometry, field synthesis and lens.
#pragma once
#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <cstdio>
#include <vector>
#include <random>
#include <io.h>
#include <fcntl.h>

using namespace std;
using u32 = uint32_t;
using u8 = uint8_t;
constexpr float PI=3.1415926535897932f, TAU=2*PI;
inline float sq(float x){return x*x;}
inline float sat(float x){return min(1.f,max(0.f,x));}
inline float sm(float x){x=sat(x);return x*x*(3.f-2.f*x);}
inline float step(float a,float b,float x){return sm((x-a)/(b-a));}
inline float frac(float x){return x-floorf(x);}
inline float bell(float x){return expf(-x*x);}
inline float gauss(float x,float y){return expf(-x*x-y*y);}
inline float hard(float x){x=sat(x); x*=x; x*=x; return x*x;}
inline float pow32(float x){x=hard(x);return sq(sq(x));}
inline float wave(float x){return .5f+.5f*sinf(x);}
template<typename T> inline T mix(T a,T b,float x){return a+(b-a)*x;}
struct V{
    float x,y,z;
    V()=default;
    constexpr V(float _x,float _y,float _z):x(_x),y(_y),z(_z){}
    explicit constexpr V(float a):x(a),y(a),z(a){}
    V operator-() const {return {-x,-y,-z};}
    V operator+(V b) const {return {x+b.x,y+b.y,z+b.z};}
    V operator-(V b) const {return {x-b.x,y-b.y,z-b.z};}
    V operator*(V b) const {return {x*b.x,y*b.y,z*b.z};}
    V operator*(float b) const {return {x*b,y*b,z*b};}
    V operator/(float b) const {return *this*(1/b);}
    V& operator+=(V b){return *this=*this+b;}
    V& operator-=(V b){return *this=*this-b;}
    V& operator*=(float b){return *this=*this*b;}
};
inline V operator*(float a,V b){return b*a;}
inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float length(V a){return sqrtf(dot(a,a));}
inline V unit(V a){return a*(1.f/sqrtf(1.e-18f+dot(a,a)));}
inline V cap(V a){return {sat(a.x),sat(a.y),sat(a.z)};}
inline V radial(float a){return {sinf(a),0,cosf(a)};}
constexpr V X{1,0,0}, Y{0,1,0}, Z{0,0,1};
inline float luma(V a){return a.x*.255f+a.y*.665f+a.z*.08f;}
inline u32 scramble(u32 x){
    x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;return x^(x>>16);
}
struct Dice{
    u32 s;
    Dice(u32 seed=0xace4):s(seed){}
    float operator()(){s=(s^s<<13);s=(s^s>>17);s=(s^s<<5);return float(s>>8)*(1.f/16777216.f);}
    float operator()(float a,float b){return mix(a,b,(*this)());}
    int index(int n){return min(n-1,int((*this)()*n));}
};
constexpr int TN=1024,TM=TN-1;
float rnd[TN*TN],cloud[TN*TN];
inline float texture(float x,float y,const float *buf=rnd,bool smooth=true){
    int i=(int)floorf(x),j=(int)floorf(y);
    float a=x-i,b=y-j;
    if(smooth){a=a*a*(3-2*a);b=b*b*(3-2*b);}
    int ix=i&TM,ix1=(i+1)&TM,iy=(j&TM)*TN,iy1=((j+1)&TM)*TN;
    return mix(mix(buf[iy+ix],buf[iy+ix1],a),mix(buf[iy1+ix],buf[iy1+ix1],a),b);
}
inline float fBm(float x,float y){return texture(x*64,y*64,cloud,false);}
inline float noise(float x,float y){return texture(x,y);}
inline void initTexture(){
    Dice d(32361);for(auto &a:rnd)a=d(-1,1);
    for(int j=0;j<TN;j++)for(int i=0;i<TN;i++){
        float v=0;
        for(int k=0;k<=6;k++){
            int period=16<<k;
            float x=1.f*i*(1<<k)/64, y=1.f*j*(1<<k)/64;
            int ii=int(x),jj=int(y);
            float a=sm(frac(x)),b=sm(frac(y));
            auto tex=[&](int x,int y){return rnd[((x&(period-1))+k*77&TM)+TN*((y&(period-1))+k*133&TM)];};
            v+=powf(.55f,k)*mix(mix(tex(ii,jj),tex(ii+1,jj),a),mix(tex(ii,jj+1),tex(ii+1,jj+1),a),b);
        }
        cloud[i+j*TN]=v;
    }
}
struct Lens {
    V pos,dir,right,up;float f;
    V project(V p) const {
        V a=p-pos;float z=dot(a,dir),q=f/max(.01f,z);
        return {.5f+q*dot(a,right),.5f-q*dot(a,up),z};
    }
    V ray(float x,float y) const {return dir+((x-.5f)*right+(.5f-y)*up)/f;}
};
float tm,u,passage;
Lens cam;
V sun=unit({-.84f,.49f,-.40f}),orb=unit({-.215f,.224f,-1});
void camera(float t) {
    tm=t;u=t/10;passage=step(1.1f,7.25f,t);
    float k=mix(u,sm(u),.42f),r=step(.4f,9.55f,t);
    cam.pos={mix(6.f,-4.3f,k),5.8f+10.9f*r+.48f*sinf(u*PI),mix(93.f,61.f,k)};
    V aim={mix(1.55f,-.05f,k),mix(14.6f,11.2f,k)+1.6f*sinf(u*PI),-4.f};
    cam.dir=unit(aim-cam.pos);cam.right=unit(cross(cam.dir,Y));cam.up=cross(cam.right,cam.dir);
    cam.f=1.06f+.1f*sm(u);
}

enum Material:u8 {SKY,SAND,MESA,WALL,STONE,IVORY,OCHRE,RUST,SLATE,EBONY,TILE,GLAZE,BRASS,GOLD,COPPER,DARK,DOOR,BRONZE,SILK,EMBER,ROCK};
struct Paint {
    Material m;
    u8 val, pat;
    Paint()=default;
    Paint(Material mat,float tint=1,int motif=0):m(mat),val(u8(clamp(int(tint*160),0,255))),pat(u8(motif)){}
};
struct Face { V a,b,c,n; Paint mat; };
vector<Face> city;
void tri(V a,V b,V c,Paint p){
    V n=cross(b-a,c-a);
    if(dot(n,n)>1.e-13f)city.push_back({a,b,c,unit(n),p});
}
void quad(V a,V b,V c,V d,Paint p){tri(a,b,c,p);tri(c,d,a,p);}
void cuboid(V center,V a,V b,V c,Paint p){
    V A=center-a-b-c,B=center+a-b-c,C=center+a+b-c,D=center-a+b-c,E=A+2*c,F=B+2*c,G=C+2*c,H=D+2*c;
    quad(E,F,G,H,p);quad(D,C,B,A,p);quad(A,E,H,D,p);quad(F,B,C,G,p);quad(H,G,C,D,p);quad(A,B,F,E,p);
}
void box(float x,float y,float z,float w,float h,float d,Paint p){
    cuboid({x,y+.5f*h,z},.5f*w*X,.5f*h*Y,.5f*d*Z,p);
}
void beam(V a,V b,float w,Paint p,float thick=-1){
    V axis=unit(b-a);V t=unit(cross(axis,fabsf(axis.z)>.9?Y:Z));
    cuboid((a+b)*.5f,(b-a)*.5f,.5f*w*t,.5f*(thick<0?w:thick)*cross(axis,t),p);
}
void frustum(V center,float r,float r2,float h,int n,Paint mat,float rot=0,bool seal=true){
    V top=center+Y*h;
    for(int i=0;i<n;i++){
        float a=rot+TAU*i/n,b=rot+TAU*(i+1)/n;
        V u=radial(a),v=radial(b);
        quad(center+r*u,center+r*v,top+r2*v,top+r2*u,mat);
        if(seal&&r2>.001)tri(top,top+r2*u,top+r2*v,mat);
        if(seal&&r>.001)tri(center,center+r*v,center+r*u,mat);
    }
}
void ring(V o,float r,float w,float d,int n,Paint mat,V ex=X,V ey=Y,float start=0,float end=TAU){
    V off=unit(cross(ex,ey))*d*.5f;
    auto point=[&](int j){float a=mix(start,end,float(j)/n);return cosf(a)*ex+sinf(a)*ey;};
    for(int i=0;i<n;i++){
        V a=point(i),b=point(i+1);V l=o+(r-.5f*w)*a,h=o+(r+.5f*w)*a,m=o+(r-.5f*w)*b,k=o+(r+.5f*w)*b;
        quad(l+off,h+off,k+off,m+off,mat);quad(h-off,l-off,m-off,k-off,mat);
        quad(h+off,h-off,k-off,k+off,mat);quad(l-off,l+off,m+off,m-off,mat);
    }
}
