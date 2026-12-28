// A5 / authored CPU renderer. city.exe <width> <shadow resolution> <frame indices...>
// If no indices are passed, accepts a live sequence of subframe numbers on stdin.
#include "palace.h"
#include "light.h"
#include "gust.h"
#include "swifts.h"
using namespace std::chrono;
struct Bloom {
    vector<V> map; int w;
    V read(float x,float y) const {
        x=clamp(x*w-.5f,0.f,w-1.001f);y=clamp(y*w-.5f,0.f,w-1.001f);
        int i=int(x),j=int(y);
        return mix(mix(map[i+j*w],map[i+1+j*w],x-i),mix(map[i+(j+1)*w],map[i+1+(j+1)*w],x-i),y-j);
    }
    void build(int factor){
        w=W/factor;
        map.assign(w*w,V{});
        for(int j=0;j<w;j++)for(int i=0;i<w;i++){
            V a{};
            for(int b=0;b<factor;b++)for(int c=0;c<factor;c++){
                V col=frame[(i*factor+c)+(j*factor+b)*W];
                a+=col*step(.58f,1.21f,luma(col));
            }
            map[i+j*w]=a/sq(float(factor));
        }
        vector<V> tmp(w*w);
        for(int n=0;n<3;n++)for(int r=0;r<2;r++){
            for(int j=0;j<w;j++)for(int i=0;i<w;i++){
                int k=i+j*w;
                int d=r==0?1:w,ix=r==0?i:j;
                tmp[k]=(map[k-min(ix,2)*d]+map[k+min(w-1-ix,2)*d]+4*(map[k-min(ix,1)*d]+map[k+min(w-1-ix,1)*d])+6*map[k])*.0625f;
            }
            tmp.swap(map);
        }
    }
};
float filmic(float x){
    x=max(x,0.f);
    if(x<.746f)return x;
    float y=x-.746f;
    return .746f+.254f*(1.f-1.f/(1.f+3.937f*y+5.1f*y*y));
}
void develop(){
    Bloom small,large;small.build(4);large.build(24);
    vector<u8> rgb(3*W*W);
    for(int j=0;j<W;j++)for(int i=0;i<W;i++){
        float x=(i+.5f)/W,y=(j+.5f)/W;
        int k=j*W+i;V a=frame[k];
        V b=small.read(x,y),c=large.read(x,y);
        a+=b*.113f+c*.092f;
        float vignette=1-.344f*(sq(x-.5f)+sq(y-.47f));
        float grain=(float(scramble(k+int(tm*30)*53387u)&65535)/65535-.5f)*.018f;
        a=(a-V(.045f))*1.05f*vignette;
        a=V{filmic(a.x),filmic(a.y),filmic(a.z)}+V{.007f,.012f,.021f}+V(grain);
        rgb[3*k]=u8(sat(a.x)*255+.5f);rgb[3*k+1]=u8(sat(a.y)*255+.5f);rgb[3*k+2]=u8(sat(a.z)*255+.5f);
    }
    fwrite(rgb.data(),1,rgb.size(),stdout);
    fflush(stdout);
}
int main(int argc,char **argv){
    _setmode(_fileno(stdout),_O_BINARY);
    if(argc>1)W=atoi(argv[1]);if(argc>2)S=atoi(argv[2]);
    surface.resize(W*W);shadow.resize(S*S);frame.resize(W*W);
    initTexture();Palace::build();desert();
    auto count=city.size();
    fprintf(stderr,"%zu triangles, %zu flags\n",count,Palace::flags.size());
    auto run=[&](float idx){
        camera((idx+.5f)/30.f);Dunes::setup();
        city.resize(count);Palace::flyingSilk();swifts();
        auto t0=steady_clock::now();geometry();
        auto t1=steady_clock::now();illuminate();
        auto t2=steady_clock::now();gust();
        auto t3=steady_clock::now();develop();
        auto t4=steady_clock::now();
        auto ms=[](auto v){return (int)duration_cast<milliseconds>(v).count();};
        fprintf(stderr,"f%06.1f  raster %d  light %d  wind %d  post %d  total %dms\n",idx,ms(t1-t0),ms(t2-t1),ms(t3-t2),ms(t4-t3),ms(t4-t0));
    };
    if(argc>3)for(int i=3;i<argc;i++)run(atof(argv[i]));
    else {float v;while(scanf("%f",&v)==1)run(v);}
    return 0;
}
