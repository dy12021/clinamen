// Spectral key: smoked blue, lapis, ochre and late apricot sunlight.
// Light is accumulated in a hand-tuned display-referred space before bloom.
#pragma once
#include "fields.h"
inline V skyPlate(V ray){
    float slope=ray.y/(-ray.z+.0001f),x=ray.x/(-ray.z+.0001f);
    float d=length(ray-orb);
    float h=step(.005f,.49f,slope);
    V sky=mix(V{1.29f,.823f,.499f},V{.351f,.615f,.636f},step(.01f,.248f,slope));
    sky=mix(sky,V{.037f,.217f,.323f},step(.18f,.536f,slope));
    float wx=x-.0021f*tm;
    float wy=slope-.045f*x-.019f*sinf(x*9+.8f);
    float curl=fBm(wx*3.1f+7,wy*8.7f-3);
    float f=fBm(wx*4.31f+1.82f,wy*26.4f+curl*.28f);
    float l=fBm(wx*13.3f-2.9f,wy*83.f+.72f*f-.13f*tm);
    float n=fBm(wx*22.4f,wy*241.f+curl*3.3f);
    float air=step(.14f,1.09f,f*.59f+curl*.69f+l*.13f+n*.067f);
    float a=step(.054f,.187f,slope);
    float veil=step(.1f,1.13f,f+.256f*l+.08f*n);
    float fill=step(-.19f,.425f,wy);
    V cirrus=mix(V{1.36f,.78f,.39f},V{1.18f,1,.757f},a);
    sky=mix(sky,cirrus,.53f*air+.13f*veil+.085f*step(.41f,.88f,n*.47f+f*.79f)*fill);
    float cloudline=step(-.22f,.49f,.69f*f+.44f*curl+.21f*l-.12f*n);
    sky=mix(sky,V{1.395f,.993f,.578f},.54f*cloudline*step(.22f,.062f,slope));
    sky+=V{.561f,.349f,.108f}*bell(d/.187f);
    sky+=V{.87f,.507f,.174f}*bell(d/.096f);
    sky+=V{1.58f,.731f,.234f}*bell((d-.0715f)/.0056f)*.19f;
    float inside=step(.0722f,.0709f,d);
    sky=mix(sky,V{2.81f,2.14f,1.4f}*(1-.24f*air-.27f*cloudline*step(.212f,.097f,slope)),inside);
    float fleck=noise(x*495,slope*495);
    sky+=V{.9f,.79f,.63f}*step(.947f,1,fleck)*step(.213f,.445f,slope)*.36f;
    return sky;
}
inline float occlusion(int i,int j,float z,V normal,V ray){
    static constexpr int ax[]={1,-2,1,2,-4,5,-2,-4,7,-9,6,8,-17,16,-7,-12};
    static constexpr int ay[]={0,1,-2,3,-1,-3,6,-6,4,2,-9,11,-3,-10,19,-18};
    V n{dot(normal,cam.right),-dot(normal,cam.up),dot(normal,ray)};
    float a=0;
    for(int k=0;k<16;k++){
        int x=i+ax[k],y=j+ay[k];if(x<0||y<0||x>=W||y>=W)continue;
        float inv=surface[y*W+x].inv;if(!inv)continue;
        float zz=1/inv;if(zz>z+1.56f)continue;
        V v{ax[k]*zz/(W*cam.f),ay[k]*zz/(W*cam.f),zz-z};float d=dot(v,v);
        a+=sat((dot(v,n)-.012f)/sqrtf(.0001f+d)-.05f)*sat(1-.17f*d);
    }
    return min(.58f,a*.089f);
}
inline V sand(V p,V n,V rd,float l,float vis,float z){
    float rough=fBm(p.x*.247f,p.z*.211f),smooth=fBm(p.x*.049f+1.34f,p.z*.046f);
    float drift=p.x+11.f-.095f*tm;
    float curl=noise(.52f*drift,p.z*.89f);
    float phase=drift*.398f+(p.z-.41f*p.y)*.89f+smooth*.62f+rough*.223f+.056f*curl+.106f*sinf(p.z*.67f+p.x*.936f);
    float phase2=phase*(TAU/.351f);
    float f=sinf(phase2),f2=cosf(phase2*2-.35f);
    float ridge=f+.29f*f2+.19f*sinf(phase2*1.16f+curl);
    float weight=(.51f+.23f*smooth+.26f*rough+.14f*curl)*step(.14f,.439f,-dot(rd,n))*step(85,28,z);
    float fine=noise(p.x*41.07f+p.y*11.67f,p.z*42.75f);
    float nl=l+.076f*ridge*weight+.027f*rough+.007f*curl;
    float k=step(-.021f,.85f,nl);
    V shade=mix(V{.186f,.112f,.174f},V{.451f,.225f,.181f},sat(n.y-.184f+.2f*n.z));
    V base=mix(V{.876f,.395f,.156f},V{1.172f,.794f,.404f},k);
    float sunlit=step(.025f,.414f,nl)*vis;
    V c=mix(shade,base,sunlit);
    c*=.985f+.032f*rough+.046f*smooth+.019f*curl+weight*.028f*ridge+.033f*fine;
    float rim=hard(1+dot(rd,n));
    c+=V{.37f,.215f,.12f}*rim*(vis*.7f+.16f);
    c+=V{.081f,.038f,.016f}*step(.55f,1,fine);
    return c;
}
inline V masonry(Paint p,V a,V n,V rd,float lam,float vis,float ao,float z){
    float x=(fabsf(n.z)>fabsf(n.x)?a.x:a.z)+.16f*a.y;
    float y=fabsf(n.y)>.72f?a.z+.331f*a.x:a.y;
    float mott=fBm(x*1.28f,y*1.28f);
    float fleck=noise(x*15.68f,y*15.68f);
    float mineral=fBm(x*.37f+2.4f,y*.465f);
    float course=y*2.51f+fleck*.039f+mott*.058f;
    float courseID=floorf(course);
    float offset=noise(36,courseID)*.521f;
    float block=x*.86f+offset+mott*.022f;
    float variation=noise(floorf(block),courseID);
    float seam=min(min(frac(course),1-frac(course)),min(frac(block),1-frac(block))*2.74f);
    float crack=step(.084f,.006f,seam);
    float wet=step(.08f,.62f,-mineral-.227f*mott);
    float v=sat(lam);
    float direct=vis*step(-.038f,.18f,lam)*(.25f+.752f*sqrtf(v));
    float top=step(-.85f,.96f,n.y);
    float facing=sat(.53f-.37f*n.x+.29f*n.z);
    V cool=mix(V{.128f,.086f,.118f},V{.507f,.397f,.367f},top);
    cool+=V{.077f,.042f,.029f}*(facing-.5f);
    V sunlit{1.144f,.764f,.416f};
    V shade=cool;
    float spec=0,grout=.125f,tint=p.val/160.f;
    switch(p.m){
    case WALL:shade*=.864f;sunlit=V{.972f,.56f,.274f};break;
    case STONE: break;
    case IVORY:shade=shade*V{1.126f,1.18f,1.18f};sunlit={1.316f,.974f,.589f};grout=.104f;break;
    case OCHRE:shade=shade*V{.943f,.741f,.67f};sunlit={1.13f,.607f,.217f};break;
    case RUST:shade=shade*V{.89f,.51f,.4f};sunlit={.893f,.361f,.159f};break;
    case SLATE:shade=shade*V{.63f,.66f,.74f};sunlit={.62f,.496f,.338f};break;
    case EBONY:shade={.074f,.052f,.052f};sunlit={.217f,.109f,.072f};break;
    case DOOR:shade={.12f,.064f,.049f};sunlit={.38f,.213f,.091f};break;
    case DARK:shade={.045f,.029f,.037f};sunlit={.106f,.058f,.045f};break;
    case TILE:case GLAZE:{
        float band=sin(29*x+2.24f*y)*cosf(31.1f*y);
        float mosaic=.72f+.148f*variation+.173f*mott+.10f*fleck+.092f*band;
        bool glaze=p.m==GLAZE;
        shade=mix(V{.027f,.078f,.111f},V{.103f,.457f,.459f},top)*(glaze?1.07f:.78f);
        sunlit=mix(V{.149f,.459f,.438f},V{.492f,.868f,.746f},mosaic);
        tint*=.789f+.271f*mosaic+(p.pat==1?.041f:0);
        spec=glaze?1.62f:.71f;
        grout=.048f;
        break;
    }
    case BRONZE:case BRASS:case GOLD:case COPPER:{
        bool gold=p.m==GOLD,brick=p.m==COPPER;
        shade=mix(V{.25f,.112f,.041f},V{.801f,.456f,.172f},top);
        sunlit=V{1.626f,1.004f,.41f};
        spec=gold?3.9f:1.69f;grout=0;
        if(brick){shade=shade*V{.708f,.77f,.94f};sunlit={1.20f,.658f,.278f};}
        if(p.m==BRONZE)tint*=.65f;
        if(gold)tint*=1.21f;
        break;
    }
    case SILK:shade={.482f,.065f,.048f};sunlit={1.209f,.152f,.052f};grout=0;break;
    case EMBER:return V{2.27f,1.29f,.38f}*(.94f+.16f*sinf(x*19.35f+tm*6.67f));
    case ROCK:shade*=.68f;sunlit={.91f,.506f,.284f};break;
    default:break;
    }
    V c=mix(shade,sunlit,direct);
    float crust=noise(x*3.35f,y*2.67f);
    float stains=step(.61f,1.05f,noise(2.87f*x,.69f*y)+.17f*mott+.32f*mineral);
    float g=1+.049f*mott+.061f*fleck+.053f*mineral+.068f*variation-grout*crack-.139f*wet-.088f*stains;
    if(p.m==GLAZE||p.m==TILE||p.m==BRASS||p.m==COPPER){
        float worn=step(.726f,1.19f,mott*.79f+.59f*crust+.33f*fleck);
        c=mix(c,mix(cool*.871f,V{.847f,.519f,.267f},direct),worn*.92f);
    }
    if(spec>0){
        V hv=unit(sun-rd);float half=dot(n,hv);
        float fres=hard(1+dot(n,rd));
        float highlight=pow32(half);
        c+=V{1.11f,.844f,.541f}*(spec*vis*(.15f*highlight+.84f*sq(sq(highlight))+.113f*fres));
        c+=V{.31f,.429f,.441f}*(.28f*spec*n.y*n.y);
    }
    return c*(g*tint*(1-ao*(1-.37f*direct)));
}
inline V aerial(V col,V p,float z,V ray,Material m){
    float d=length(ray-orb);
    float axial=bell(d/.281f);
    float ground=step(17.81f,1.61f,p.y);
    float close=step(23,66,z);
    float distance=max(0.f,z-41.f);
    float dens=.0038f*distance+.0034f*max(.0f,z-15.f)*ground+.00084f*max(0.f,z-37)+.0051f*max(.0f,z-92.0f);
    float f=1-expf(-dens);
    V fog=mix(V{.549f,.502f,.503f},V{1.285f,.829f,.411f},ground*.69f+.31f*axial);
    fog+=V{.263f,.157f,.051f}*axial;
    if(m==MESA){
        fog=mix(V{1.13f,.713f,.424f},V{.797f,.693f,.597f},step(14,62,p.y));
        fog+=V{.266f,.177f,.066f}*axial;
        f=step(81,346,z)*.69f+.242f+.18f*ground;
    }
    col=mix(col,fog,sat(f));
    col+=V{.19f,.104f,.039f}*(axial*close);
    return col;
}
void illuminate(){
    for(int j=0;j<W;j++)for(int i=0;i<W;i++){
        int k=i+j*W;
        Pixel pix=surface[k];
        V ray=cam.ray((i+.5f)/W,(j+.5f)/W);
        V rd=unit(ray);
        V &C=frame[k];
        if(pix.inv<=0){C=skyPlate(rd);continue;}
        float z=1.f/pix.inv;
        V p=cam.pos+z*ray;
        V n=unit(pix.n);
        if(pix.p.m!=SAND&&dot(rd,n)>0)n=-n;
        float l=dot(sun,n);
        float vis=pix.p.m==MESA?1:visibility(p+n*.028f,l);
        if(pix.p.m==SAND)C=sand(p,n,rd,l,vis,z);
        else if(pix.p.m==MESA){
            C=mix(V{.366f,.22f,.209f},V{.877f,.499f,.257f},step(0,.89f,l));
            C*=.96f+.081f*fBm(.32f*p.x,.38f*p.y);
        }
        else C=masonry(pix.p,p,n,rd,l,vis,occlusion(i,j,z,n,ray),z);
        C=aerial(C,p,z,rd,pix.p.m);
    }
}
