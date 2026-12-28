// Masonry, turquoise faience and bronze. Dimensions are in scene metres.
#pragma once
#include "common.h"
namespace Palace {
Dice cut(0x1981u);
struct Pennant { V start; float len,h,seed; Paint colour; };
vector<Pennant> flags;
void flag(V start,float w,float h){
    flags.push_back({start,w,h,cut(1,47),Paint(SILK,cut(.73,1.24))});
}
void flyingSilk(){
    for(auto &f:flags){
        auto point=[&](float u,float v){
            float p=f.seed-9.1f*tm+8*u-v*.7f;
            float tear=1-u*.29f*frac(v*3+.47f)-u*u*.42f*v;
            float a=u*tear;
            return f.start+V{f.len*a+.035f*sinf(p)*u,v*-f.h*(1-.57f*a)-f.len*a*.304f+f.h*a*(.12f*sinf(p+.9f)+.08f*sinf(2.2f*p+2.f)),f.len*a*(.12f*sinf(p)+.075f*sinf(.54f*p+1.2f))};
        };
        for(int j=0;j<6;j++)for(int i=0;i<17;i++){
            float a=float(i)/17,b=float(i+1)/17,c=float(j)/6,d=float(j+1)/6;
            if(i>6&&noise(i+f.seed,j)>.64f)continue;
            quad(point(a,c),point(b,c),point(b,d),point(a,d),j==5?Paint(BRASS):f.colour);
        }
    }
}
V archEdge(float a,float width,float height,float rise){
    float x=cosf(a);
    return {width*x,height+width*(sinf(a)+rise*(1-fabsf(x))),0};
}
void arch(V base,float r,float h,float rise,float rim,float depth,Paint p,bool black=true,int n=16){
    V d=Z*depth,w=Y*h;
    for(int i=0;i<n;i++){
        float a=i*PI/n,b=(i+1)*PI/n;
        V q=base+archEdge(a,r,h,rise),s=base+archEdge(b,r,h,rise),u=base+archEdge(a,r+rim,h,rise),v=base+archEdge(b,r+rim,h,rise);
        quad(q,u,v,s,p);quad(q,s,s-d,q-d,p);quad(v,u,u-d,v-d,p);quad(u-d,q-d,s-d,v-d,p);
        if(black)tri(base+w-d*.65f,q-d*.65f,s-d*.65f,DARK);
    }
    for(float a:{-1.f,1.f})
        box(base.x+a*(r+.5f*rim),base.y,base.z-depth*.5f,rim,h,depth,p);
    if(black)quad(base-r*X-d*.65f,base+r*X-d*.65f,base+r*X+w-d*.65f,base-r*X+w-d*.65f,DARK);
}
// A pointed vaulted opening. Carved voussoirs continue through the wall thickness.
void gallery(V base,float r,float h,float rise,float total,float depth,Paint stone,int n=18){
    V d=depth*Z;
    for(int i=0;i<n;i++){
        V a=base+archEdge(i*PI/n,r,h,rise),b=base+archEdge((i+1)*PI/n,r,h,rise);
        V c{a.x,base.y+total,base.z},e{b.x,base.y+total,base.z};
        quad(a,c,e,b,stone);quad(a-d,b-d,e-d,c-d,stone);quad(a,b,b-d,a-d,stone);quad(c,c-d,e-d,e,stone);
    }
    arch(base+.06f*Z,r-.055f,h,rise,.18f,.12f,Paint(IVORY,.86f),false,n);
    for(int i=0;i<n;i++){
        float a=(i+.085f)*PI/n,b=(i+.915f)*PI/n;
        V p=base+.071f*Z;Paint st(IVORY,cut(.68,1.05));
        quad(p+archEdge(a,r,h,rise),p+archEdge(b,r,h,rise),p+archEdge(b,r+.125f,h,rise),p+archEdge(a,r+.125f,h,rise),st);
    }
}
void pillars(V base,float r,float h,bool elaborate=true,Material mat=IVORY){
    auto part=[&](float y,float a,float b,float height,Paint p){
        frustum(base+Y*y,a*r,b*r,height,elaborate?12:7,p);
    };
    box(base.x,base.y,base.z,3.02f*r,.86f*r,3.02f*r,STONE);
    part(.86f*r,1.57f,1.05f,.68f*r,mat);
    part(1.54f*r,1,.84f,h-3.18f*r,mat);
    part(h-1.64f*r,.93f,1.58f,1.02f*r,mat);
    box(base.x,base.y+h-.62f*r,base.z,3.27f*r,.62f*r,3.27f*r,mat);
    if(!elaborate)return;
    for(float y:{1.53f*r,h-2.14f*r,h-1.84f*r,h-.86f*r})part(y,1.075f,1.1f,.2f*r,BRASS);
    part(h-2.88f*r,.945f,.935f,.67f*r,TILE);
}
void spike(V base,float k){
    frustum(base,.24f*k,.105f*k,.81f*k,10,BRASS);
    frustum(base+.78f*k*Y,.09f*k,.29f*k,.34f*k,10,GOLD);
    frustum(base+1.12f*k*Y,.29f*k,.035f*k,.48f*k,10,GOLD);
    frustum(base+1.6f*k*Y,.056f*k,0,.89f*k,9,BRASS);
}
void diamond(V pos,float w,float h,float d,Paint p){
    V t=pos+Y*h,l=pos-X*w,r=pos+X*w,b=pos-Y*h,c=pos+Z*d;
    tri(t,l,c,p);tri(r,t,c,p);tri(b,r,c,p);tri(l,b,c,p);
}
void crown(V o,float r,float h,bool rich,Material body=GLAZE){
    int n=rich?80:32;
    // The meridian is a chain of twelve sections including the inverted cusp.
    float radii[]={.90f,.97f,1,1.003f,.985f,.94f,.855f,.735f,.58f,.408f,.245f,.116f,.055f,.023f};
    float heights[]={-.105f,-.036f,.044f,.145f,.255f,.36f,.47f,.57f,.66f,.743f,.814f,.884f,.946f,1};
    for(int j=0;j<n;j++){
        V q=radial(j*TAU/n),s=radial((j+1)*TAU/n);
        int repeat=rich?4:2;
        float tint=cut(.965,1.038);
        for(int i=0;i<13;i++){
            auto point=[&](V a,int i,float ext=0.f){return o+(r*radii[i]+ext)*a+h*heights[i]*Y;};
            V a=point(q,i),b=point(s,i),c=point(s,i+1),e=point(q,i+1);
            Paint p(body,tint,(j/repeat)%2+1);
            if(i==0||i==11||i==12)p=BRASS;
            quad(a,b,c,e,p);
            if(j%repeat==0){
                if(i<11){
                    float w=(rich?.015f:.024f)*r*(.47f+.53f*radii[i]);
                    beam(point(q,i,.008f*r),point(q,i+1,.008f*r),w,BRASS,w*.74f);
                }
            }
            if(i==4&&j%repeat==repeat/2-1&&rich){
                V A=point(s,i-1,.012f*r),B=point(s,i+2,.012f*r),C=point(s,i,.019f*r),left=cross(Y,s)*(.052f*r);
                quad(A,C+left,B,C-left,BRASS);
                quad(A+.06f*r*Y+.007f*s,C+left*.62f+.007f*s,B-.065f*r*Y+.007f*s,C-left*.62f+.007f*s,TILE);
            }
        }
    }
    frustum(o-.106f*h*Y,r*.98f,r*1.023f,.038f*h,n,BRASS);
    frustum(o-.072f*h*Y,r*1.025f,r*1.013f,.045f*h,n,body);
    frustum(o-.027f*h*Y,r*1.022f,r*1.022f,.025f*h,n,GOLD);
    spike(o+h*Y,rich?1.19f:.18f*r+.22f);
}
void merlons(float x,float y,float z,float w,int n,float k=1,bool ruined=false){
    float d=w/n;
    for(int i=0;i<n;i++){
        if(ruined&&cut()<.27f)continue;
        float a=x+(i-(n-1)*.5f)*d,h=k*(ruined?cut(.25f,1):1);
        box(a,y,z,d*.71f,h*.39f,k*.48f,Paint(STONE,cut(.85f,1.06f)));
        if(h>.64f*k)box(a,y+.39f*h,z,d*.46f,h*.29f,k*.44f,IVORY);
    }
}
void panel(float x,float y,float z,float w,float h,Paint p){
    quad({x-.5f*w,y,z},{x+.5f*w,y,z},{x+.5f*w,y+h,z},{x-.5f*w,y+h,z},p);
}
void windows(float x,float y,float z,float count,float stride,float h,float r,bool rich=false){
    for(int j=0;j<int(count);j++){
        V a{x+(j-(count-1)*.5f)*stride,y,z};
        arch(a+.104f*Z,r,h,.29f,r*.23f,.126f,rich?Paint(IVORY):Paint(STONE,.8f),true,8);
        if(rich){
            box(a.x,y-.11f,z+.06f,r*2.63f,.15f,.33f,BRASS);
            diamond(a+Y*(h+r*1.69f)+Z*.1f,r*.33f,r*.57f,.04f,BRASS);
            if(cut()>.68f)diamond(a+Z*.033f+Y*.153f,r*.125f,.126f,.011f,BRASS);
        }
    }
}
void turret(float x,float bottom,float z,float r,float h,int style,bool ruin=false){
    float top=bottom+h;
    int n=style==0?12:8;float rot=PI/n;
    auto level=[&](float y,float a,float b,float height,Paint p){
        frustum({x,top+y*r,z},a*r,b*r,height*r,n,p,rot);
    };
    frustum({x,bottom,z},1.18f*r,.81f*r,h,n,Paint(style==1?IVORY:STONE,cut(.82,1.04)),rot);
    for(float s:{.27f,.55f}){
        float w=.85f+.37f*(1-s);
        float y=bottom+h*s;
        frustum({x,y,z},(w+.05f)*r,(w+.04f)*r,.09f*r,n,BRASS,rot);
        frustum({x,y+.09f*r,z},w*r,w*r,.24f*r,n,style==1?TILE:OCHRE,rot);
        frustum({x,y+.33f*r,z},(w+.04f)*r,(w+.03f)*r,.08f*r,n,IVORY,rot);
    }
    for(int i=0;i<n;i++){
        V v=radial(TAU*i/n),k=cross(Y,v);
        V q=V{x,bottom,z}+Y*h*.58f+r*.985f*v,e=V{x,top,z}-r*Y*.93f+r*.85f*v;
        quad(q-k*r*.11f,q+k*r*.11f,e+k*r*.097f,e-k*r*.097f,DARK);
        if(!ruin)beam(q+k*r*.196f,e+k*r*.202f,r*.046f,BRASS);
    }
    level(-.91f,.91f,.92f,.14f,BRASS);
    level(-.77f,.89f,.90f,.23f,TILE);
    level(-.54f,.91f,1.21f,.46f,IVORY);
    level(-.08f,1.26f,1.26f,.16f,BRASS);
    for(int i=0;i<n;i++){
        if(ruin&&cut()>.54f)continue;
        V a=radial(i*TAU/n),b=radial((i+1)*TAU/n),o=V{x,top+.08f*r,z};
        float h=ruin?cut(.24f,1.33f):1.17f;
        frustum(o+a*r*.77f,r*.097f,r*.072f,h*r,6,IVORY);
        if(ruin){
            frustum(o+a*r*.77f+Y*h*r,r*.077f,r*.046f,r*.09f,6,Paint(ROCK,.63f));
            beam(o+a*r*.77f,o+a*r*.88f+Y*r*.22f,.26f*r,STONE);
        }
        if(!ruin)beam(o+r*(a*.77f+1.16f*Y),o+r*(b*.77f+1.16f*Y),.094f*r,BRASS);
        cuboid(o+1.11f*r*a+.118f*r*Y,r*.147f*cross(Y,a),r*.153f*Y,.082f*r*a,STONE);
    }
    if(ruin)return;
    level(1.16f,.92f,1.01f,.17f,IVORY);
    level(1.33f,1.05f,1.05f,.06f,GOLD);
    if(style==0||style==1)crown({x,top+1.48f*r,z},r*.879f,r*1.27f,false,style==1?GLAZE:COPPER);
    else {
        level(1.39f,.99f,.12f,1.77f,TILE);spike({x,top+3.16f*r,z},r*.43f);
    }
}
void gatehouse(float x,float floor,float z,float width,float h,float deep,bool grand){
    float r=width*.281f,base=floor,ch=h-1.39f*r-.162f*h;
    Paint body(IVORY,grand?1:.89f);
    gallery({x,base,z},r,ch,.39f,h,deep,body,24);
    float side=(width*.5f-r);
    for(float s:{-1.f,1.f}){
        float a=x+s*(r+.5f*side);
        box(a,base,z-.5f*deep,side,h,deep,body);
        box(a+s*.235f*side,base,z+.105f,side*.44f,h+.47f,.48f,STONE);
        panel(a+s*.235f*side,base+.45f,z+.35f,side*.227f,h-.4f,TILE);
        box(a+s*.245f*side,base+h-.56f,z+.174f,side*.54f,.44f,.625f,BRASS);
        for(float v=.145f;v<.897f;v+=.156f)
            diamond({a+s*.235f*side,base+h*v,z+.37f},side*.095f,.046f*h,.043f,GOLD);
        float t=x+s*(width*.5f-side*.042f);
        if(grand){
            pillars({t,base,z+.22f},.23f,h+.38f,true);
            spike({t,base+h+.38f,z+.22f},.72f);
        }
        diamond({x+s*r*.87f,base+h*.772f,z+.081f},r*.179f,r*.245f,.094f,BRASS);
        diamond({x+s*r*.87f,base+h*.772f,z+.182f},r*.109f,r*.166f,.054f,TILE);
        box(a,base,z+.08f,side*1.04f,h*.09f,.83f,STONE);
    }
    arch({x,base,z+.26f},r,ch,.39f,r*.205f,.22f,TILE,false,28);
    arch({x,base,z+.285f},r-.047f,ch,.39f,.089f,.16f,GOLD,false,28);
    arch({x,base,z+.259f},r*1.193f,ch,.39f,.078f,.27f,BRASS,false,28);
    // Gold bosses in the tiled archivolt
    for(int i=0;i<23;i++){
        V p=V{x,base,z+.301f}+archEdge((i+.5f)*PI/23,1.096f*r,ch,.39f);
        diamond(p,r*.042f,r*.053f,.029f,GOLD);
    }
    for(float y:{.93f,.974f})
        box(x,base+h*y,z+.059f,width*1.031f,h*.022f,.434f,BRASS);
    box(x,base+h*.973f,z-.5f*deep,width*1.062f,h*.043f,deep+.76f,IVORY);
    box(x,base+h*1.014f,z-.5f*deep,width*1.089f,.144f,deep+.89f,BRASS);
    merlons(x,base+h*1.014f+.14f,z-.16f,width,grand?12:9,grand?.81f:.66f,true);
    if(grand){
        for(int i=0;i<2;i++){
            float q=z-1.23f-1.7f*i;
            arch({x,base,q},r*.933f,ch,.39f,r*.124f,.28f,i==0?BRASS:TILE,false,22);
        }
        panel(x,base,z-deep-.05f,width,h,DARK);
        arch({x,base,z-deep+.071f},r*.579f,ch*.685f,.52f,.17f,.137f,COPPER,true,24);
        panel(x,base,z-deep+.011f,r*1.023f,ch*.765f,DOOR);
        V seal{x,base+ch*.571f,z-deep+.189f};
        ring(seal,1.265f,.096f,.114f,40,BRASS);
        ring(seal,.933f,.091f,.139f,40,COPPER);
        ring(seal,.588f,.23f,.165f,32,GOLD);
        for(int i=0;i<16;i++){
            float a=i*TAU/16;V p=cosf(a)*X+sinf(a)*Y;
            V q=cross(p,Z)*.09f;
            V c=seal+.67f*p+.11f*Z;
            tri(c-q,c+q,c+p*(i%2==0?.861f:.52f),GOLD);
        }
        diamond(seal+.142f*Z,.399f,.399f,.27f,GOLD);
        for(float s:{-1.f,1.f}){
            V a{x+s*2.25f,base,z-deep+1.37f};
            pillars(a,.17f,ch+.4f,true,BRONZE);
            for(int i=0;i<3;i++)box(a.x,base+i*1.83f,a.z,.45f,.17f,.49f,BRASS);
        }
        for(int i=-4;i<=4;i++)box(x+i*r*.112f,base,z-deep+.038f,.048f,ch*.756f,.063f,BRASS);
    }
}
void sanctum(){
    float x=2.1f;
    box(x,-1,-7,27,9.15f,24,Paint(STONE,.888f));
    box(x,7.78f,-7,27.85f,.38f,24.68f,IVORY);
    box(x,8.16f,-7,27.43f,.17f,24.4f,BRASS);
    // Inner drum, clerestory, star-flecked vault
    frustum({x,18.17f,-8.9f},7.38f,7.65f,.99f,24,IVORY);
    frustum({x,18.84f,-8.9f},7.86f,7.96f,.36f,32,BRASS);
    frustum({x,18.17f,-8.9f},7.26f,7.07f,2.8f,32,Paint(TILE,.79f));
    for(int i=0;i<32;i++){
        V a=radial(i*TAU/32),v=V{x,18.12f,-8.9f}+a*7.29f;
        frustum(v,.175f,.149f,2.48f,8,IVORY);
        beam(v+Y*2.48f,V{x,20.60f,-8.9f}+7.29f*radial((i+1)*TAU/32),.25f,BRASS);
    }
    crown({x,20.77f,-8.9f},6.60f,8.37f,true);
    gatehouse(x,8.29f,1.51f,11.23f,11.54f,4.3f,true);
    for(float s:{-1.f,1.f}){
        float a=x+s*9.05f;
        box(a,8.28f,-4.09f,6.55f,5.72f,10.42f,Paint(IVORY,.92f));
        windows(a,9.66f,1.13f,5,1.125f,2.425f,.371f,true);
        box(a,13.43f,-4.08f,6.81f,.27f,10.72f,BRASS);
        box(a,13.71f,-4.08f,6.95f,.33f,10.82f,IVORY);
        merlons(a,14.04f,1.12f,6.56f,9,.58f,true);
        frustum({a,14.01f,-3.28f},2.84f,2.77f,1.37f,16,STONE);
        crown({a,15.67f,-3.28f},2.64f,3.13f,false,s<0?COPPER:GLAZE);
        turret(x+s*6.46f,9.f,-3.47f,.768f,10.88f,2,s>0);
        for(int j=0;j<4;j++)pillars({x+s*(6.04f+j*1.64f),8.28f,1.52f},.197f,5.22f);
        box(a,8.29f,4.61f,7.55f,.31f,.44f,IVORY);
        merlons(a,8.60f,4.61f,7.4f,11,.59f,true);
        windows(x+s*8.93f,3.63f,5.016f,5,1.83f,2.54f,.65f,false);
        for(int j=0;j<6;j++)pillars({x+s*(4.35f+j*1.83f),2.43f,5.41f},.24f,5.36f);
        turret(x+s*13.67f,1.4f,3.21f,s<0?1.78f:1.49f,s<0?17.97f:14.71f,s<0?1:0,s>0);
        if(s<0)flag({x-13.67f,25.2f,3.27f},3.79f,.61f);
        if(s>0){
            V a{x+6.41f,13.84f,1.42f},b{x+6.74f,19.61f,1.61f};
            beam(a,b,.088f,BRONZE);
            spike(b,.251f);
            flag(b,3.72f,1.61f);
        }
    }
    for(int i=0;i<31;i++){
        float w=8.12f+.064f*i;
        box(x,-.23f,4.33f+i*.32f,w,8.52f-i*.193f,.342f,i%5==4?IVORY:Paint(STONE,cut(.83,1.04)));
    }
    for(float s:{-1.f,1.f}){
        for(int i=0;i<10;i++){
            V p{x+s*(4.32f+.1f*i),8.48f-i*.59f,4.48f+i*.984f};
            box(p.x,p.y-6.93f,p.z,.521f,7.16f,1.05f,STONE);
            box(p.x,p.y+.23f,p.z,.67f,.15f,1.094f,IVORY);
        }
    }
    box(x,.0f,16.41f,14.11f,2.56f,6.92f,STONE);
    for(int i=0;i<14;i++) box(x,-.7f,20.04f+i*.32f,9.55f+.089f*i,3.26f-i*.172f,.34f,IVORY);
    for(int i=0;i<7;i++)for(float s:{-1.f,1.f}){
        V a{x+s*(5.97f+.25f*i),.24f,16.55f+i*2.04f};
        float h=cut(3.6f,7.75f);
        if(i<2)h=9.18f-(s<0&&i==0?2.42f:0);
        if(i>1&&cut()<.41f)h=cut(1.67f,3.44f);
        pillars(a,.395f,h,true,STONE);
        if(i==1&&s>0){box(a.x,a.y+h,a.z-1.03f,1.47f,.69f,3.43f,IVORY);box(a.x,a.y+h+.69f,a.z-1.03f,1.62f,.19f,3.76f,BRASS);}
    }
}


void causeway(float x,float z,float h,int m){
    float bay=4.46f;
    for(int i=0;i<m;i++){
        float a=x+i*bay;float k=1;
        bool broken=cut()<.27f&&i!=1;
        float th=broken?h*cut(.42f,.76f):h;
        box(a,-1,z,1.55f,th+1,2.61f,Paint(STONE,cut(.75,1.11)));
        box(a,-1,z+.79f,1.82f,th*.56f,1.51f,STONE);
        box(a,th-2.67f,z,1.74f,.32f,2.93f,IVORY);
        if(i+1==m)break;
        if(!broken){
            gallery({a+.5f*bay,-.49f,z+1.314f},(bay-1.55f)*.5f,h-2.06f,.142f,h+.49f,2.63f,Paint(STONE,.92f),12);
            box(a+.5f*bay,h,z,bay+.09f,.27f,2.97f,IVORY);
            if(cut()<.8)merlons(a+.5f*bay,h+.27f,z+1.17f,bay,4,.76f,true);
        }else{
            for(int j=0;j<3;j++)box(a+1.02f+j*.72f,-1,z,.76f,th*cut(.14f,.75f),cut(.85f,2.31f),WALL);
        }
    }
}
void neighborhood(float x,float z,float h,float size){
    float a=x,b=z,w=size*cut(.76,1.52),d=size*cut(.74f,1.26f);
    Material color=cut()<.41f?WALL:cut()<.55f?STONE:OCHRE;
    box(a,-1,b,w,h+1,d,Paint(color,cut(.75f,1.14f)));
    box(a,h-.24f,b,w+.26f,.27f,d+.27f,Paint(IVORY,cut(.79f,1.f)));
    int n=max(1,int(w/1.11f));
    for(int i=0;i<n;i++){
        float v=a+(i-.5f*(n-1))*w/(n+1);float len=cut(.59f,1.58f);
        if(cut()<.27f)continue;
        panel(v,h-.84f-len,b+.5f*d+.025f,.41f,len,DARK);
        box(v,h-.82f-len,b+.5f*d+.046f,.62f,.068f,.19f,IVORY);
        if(cut()<.44f)panel(v,h-.73f-len,b+.5f*d+.033f,.1f,.18f,EMBER);
    }
    if(cut()<.34f){
        float r=.28f*min(w,d);
        frustum({a,h,b},r*1.09f,r,.86f,9,STONE);
        if(cut()<.21f)crown({a,h+.89f,b},r,r*1.16f,false,cut()<.58f?TILE:COPPER);
        else {
            frustum({a,h+.86f,b},r*1.039f,r*.77f,r*.48f,10,IVORY);
            frustum({a,h+.86f+r*.48f,b},r*.77f,.082f,r*.42f,10,STONE);
        }
    }else{
        for(int i=0;i<4;i++){
            if(cut()<.46f)continue;
            box(a+(i-1.5f)*w*.25f,h+.029f,b+.5f*d-.16f,w*.25f,cut(.18,1.08),.34f,STONE);
        }
    }
    if(cut()<.17f) {
        V p{a+.32f*w,h+.05f,b+.21f*d};
        float l=cut(1.94f,4.47f);
        beam(p,p+Y*l,.043f,BRONZE);
        flag(p+Y*l,cut(1.51f,3.05f),cut(.425f,.78f));
    }
}
void fissure(V start,V descent,float width,int n,Dice &rng){
    V a=start;
    for(int j=0;j<n;j++){
        V b=a+descent+X*rng(-.13f,.13f);
        float w=width*(1-float(j)/n);
        quad(a-X*w,a+X*w,b+X*w*.73f,b-X*w*.73f,EBONY);
        if(n>7&&rng()<.21f)fissure(a,descent*.67f+X*rng(-.174f,.174f),width*.47f,5,rng);
        a=b;
    }
}
void erosion(){
    Dice die(87134);
    // Dislodged voussoirs and spalled stucco at the two lower archways.
    for(float s:{-1.f,1.f}){
        float x=2.1f+s*11.06f,z=(s>0?19.55f:20.96f)+2.267f,h=s>0?11.47f:9.92f;
        for(int i=0;i<6;i++)fissure({x+die(-2,2),h-die(1.05f,4.21f),z},V{die(-.08f,.08f),-.126f,0},die(.009f,.032f),die.index(12)+8,die);
        for(int i=0;i<4;i++)fissure({x+die(-1.7f,1.7f),h-1.041f,z},V{die(-.07f,.06f),-.144f,0},.021f,15,die);
        for(int i=0;i<7;i++)fissure({2.1f+s*die(2.4f,5.44f),19.194f,1.522f},V{die(-.05f,.05f),-.139f,0},.019f,17,die);
        for(int i=0;i<90;i++){
            float a=x+die(-2.5f,2.5f),b=z-die(.27f,4.4f),r=die(.049f,.35f);
            V u=radial(die(0,TAU)),v=cross(Y,u);
            cuboid({a,h+.035f,b},r*u,r*(.21f*Y+die(-.59f,.59f)*v),r*v*.681f,Paint(STONE,die(.58f,1.f)));
        }
        for(int i=0;i<61;i++){
            float a=2.1f+s*die(1.3f,6.51f),z=die(1.74f,4.83f),r=die(.025f,.196f);
            V u=radial(die(0,TAU)),v=cross(Y,u);
            cuboid({a,8.33f,z},r*u,r*(.39f*Y+die(-.56f,.56f)*v),r*v*.69f,Paint(STONE,die(.69f,1.04f)));
        }
    }
    for(int i=0;i<247;i++){
        int j=die.index(31);
        float x=2.1f+(die()<.5f?1:-1)*(1.f-sq(die())*.952f)*(3.86f+.032f*j);
        float y=8.29f-j*.193f,z=4.33f+j*.32f+die(-.11f,.17f);
        float r=die(.04f,.172f);V a=radial(die(0,TAU)),b=cross(a,Y);
        cuboid({x,y,z},r*a*.69f,r*(.45f*Y+die(-.49f,.49f)*a),r*b*.61f,Paint(ROCK,die(.62f,1.27f)));
    }
    for(int i=0;i<197;i++){
        float x=2.1f+(die()<.5f?1:-1)*die(2.68f,6.94f);
        float y=2.56f,z=16.49f+die(-2.77f,3.31f);
        float r=die(.046f,.33f);V a=radial(die(0,TAU)),b=cross(a,Y);
        cuboid({x,y,z},r*a,r*(.44f*Y+die(-.46f,.46f)*a),r*b*.46f,Paint(ROCK,die(.55f,1.15f)));
    }
}
void suburb(){
    for(int j=-11;j<5;j++)for(int i=-14;i<=14;i++){
        float a=i*4.74f+cut(-.8f,.8f),b=j*4.62f+cut(-.9f,.9f);
        if((abs(a-2)<17&&b>-21&&b<5)||(abs(a-2)<10&&b>2)||(abs(a-2)<7&&b>-42))continue;
        if(cut()<.22f)continue;
        float h=1.51f+cut(.1f,6.4f)+cut(1.9f,8.65f)*step(16.f,-42.f,b);
        if(abs(a)<18&&b>7)h*=.85f;
        neighborhood(a,b,h,cut(3.67f,5.12f));
    }
    causeway(-44.7f,16.77f,8.12f,9);
    causeway(12.71f,13.54f,8.89f,9);
    turret(-20.47f,1.01f,16.78f,1.87f,10.74f,0,true);
    turret(21.63f,.01f,13.61f,2.04f,13.72f,0,true);
    turret(20.02f,0,-7.01f,2.09f,20.91f,0,true);
    turret(-23.15f,1.33f,-12.32f,1.63f,18.08f,2,false);
    turret(-34.13f,5.f,-21.36f,1.49f,14.55f,0,true);
    turret(-14.63f,8.11f,-22.26f,1.56f,15.56f,0,true);
    turret(15.84f,4.55f,-28.17f,1.53f,19.57f,1,false);
    turret(30.86f,1.71f,-23.77f,1.95f,22.46f,0,true);
    for(float s:{-1.f,1.f}){
        box(2.1f+s*20.12f,4.52f,-5.61f,12.64f,8.92f,13.78f,Paint(WALL,.83f));
        box(2.1f+s*20.12f,13.44f,-5.61f,12.87f,.39f,13.94f,IVORY);
        windows(2.1f+s*20.12f,9.26f,1.292f,8,1.36f,2.12f,.434f,false);
        merlons(2.1f+s*20.12f,13.83f,.97f,12.86f,14,.87f,true);
        V a{2.1f+s*23.18f,13.79f,-5.81f};
        frustum(a,4.35f,4.36f,1.96f,14,STONE);
        crown(a+Y*2.21f,4.29f,4.08f,false,COPPER);
    }
    // Gateway of the lower quarter, one wing has fallen
    for(float s:{-1.f,1.f}){
        float x=2.1f+s*11.06f;
        float z=s>0?19.55f:20.96f;
        float h=s>0?11.47f:9.92f;
        box(x,-1,z,4.98f,h+1,4.52f,STONE);
        box(x,h-.89f,z,5.28f,.34f,4.88f,IVORY);
        box(x,h-.56f,z,5.36f,.185f,4.92f,TILE);
        box(x,h-.372f,z,5.63f,.39f,5.11f,IVORY);
        windows(x,h-3.26f,z+2.28f,3,1.25f,1.14f,.406f,true);
        for(float t:{-1.f,1.f})box(x+t*2.25f,.1f,z+2.314f,.516f,h-.87f,.394f,IVORY);
        arch({x,.25f,z+2.36f},1.23f,h-5.26f,.141f,.31f,.109f,OCHRE,true);
        merlons(x,h+.028f,z+2.11f,5.36f,6,.91f,true);
        for(int i=0;i<4;i++){
            float a=x+cut(-1.9f,1.9f);
            box(a,h+.023f,z+cut(-1.1f,1.1f),cut(.32f,1.2f),cut(.39f,s>0?2.95f:1.26f),cut(.42f,1.62f),Paint(STONE,cut(.77,1.04)));
        }
    }
    // Discontinuous foreground ruins embedded in the dune face
    for(int i=0;i<1300;i++){
        float a=cut(-42.f,46.f),b=cut(18.f,40.f);
        float s=cut(.052f,.69f);
        if(fabsf(a)<8)s*=.39f;
        V q=radial(cut(0,TAU)),v=cross(Y,q);
        cuboid({a,cut(.33f,1.89f),b},q*s,(Y+cut(-.36f,.36f)*v)*s*cut(.44,1.05),v*s*.722f,Paint(ROCK,cut(.62,1.09)));
    }
}
void build(){
    city.reserve(580000);
    suburb();sanctum();erosion();
}
}
