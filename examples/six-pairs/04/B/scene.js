// 釉里生翅 · one continuous, frame-addressable tableau
// Coordinate system is 1200 × 1200, with the plane of the glass at y = 1002.
// All ornament is drawn here. The bitmaps cached by memo are local UV materials.
const Loom=(()=>{
'use strict';
const {PI,sin,cos,atan2,hypot,abs,max,min,pow,sqrt,exp}=Math;
const {TAU,clamp:sat,mix:lerp,ease:ss,rand,alpha:A,tint,paint:ink,poly,line,oval,gradient:grad,local:at,clip,surface,ribbon,stain}=C;
const path=p=>typeof p==='string'?new Path2D(p):p;
const cubic=(a,b,c,d,t)=>a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3;
const xy=(a,b,t)=>[lerp(a[0],b[0],t),lerp(a[1],b[1],t)];
const smooth=(u)=>{u=sat(u);return u*u*u*(10-15*u+6*u*u)};
function bez(a,b,c,d){return t=>[cubic(a[0],b[0],c[0],d[0],t),cubic(a[1],b[1],c[1],d[1],t)]}
function stroke(g,p,c,w=1){ink(g,p,null,c,w)}
function dots(g,x,y,r,c){oval(g,x,y,r,r,c)}
function follow(g,fn,col,w,n=40,a=0,b=1){
  const p=new Path2D();
  for(let i=0;i<=n;i++){const v=fn(lerp(a,b,i/n));if(i)p.lineTo(...v);else p.moveTo(...v)}
  stroke(g,p,col,w);return p
}
function rails(g,fn,count,gap,col,width=1,wobble=0,seed=22,steps=50){
  const r=rand(seed),p=new Path2D(), pts=[];
  for(let k=0;k<=steps;k++){
    const t=k/steps,[x,y]=fn(t),u=fn(t-.0002),v=fn(t+.0002),d=atan2(v[1]-u[1],v[0]-u[0]);
    pts.push([x,y,-sin(d),cos(d),t]);
  }
  for(let i=0;i<count;i++){
    const bias=(i-(count-1)*.5)*gap,phase=TAU*r(),drift=wobble*(r()-.45);
    for(let k=0;k<pts.length;k++){
      const [x,y,nx,ny,t]=pts[k],z=bias*(.34+.66*pow(sin(t*PI),.54))+drift*sin(phase+10*t);
      if(k)p.lineTo(x+nx*z,y+ny*z);else p.moveTo(x+nx*z,y+ny*z)
    }
  }
  stroke(g,p,col,width);
}
function dustGold(g,x,y,r,p){
  dots(g,x,y,r+.7,p.ochre);dots(g,x,y,r,p.gold);dots(g,x-r*.22,y-r*.3,r*.6,p.light)
}
function glint(g,x,y,r,k=1,angle=0){
  if(k<=0)return;
  at(g,x,y,angle,r,r,()=>{
    g.globalAlpha*=sat(k);
    stain(g,0,0,1.2,1.2,0,'#FFE9AF',.31);
    ink(g,'M-1 0 Q-.041 .017 0 .80 Q.018 .021 1 0 Q.021 -.018 0 -.80 Q-.021 -.026 -1 0Z','#FFFDE3');
    dots(g,0,0,.105,'#FFFFFF');
  })
}
function silkyGrain(g,bb,seed,frac=.10){
  const [x,y,w,h]=bb,r=rand(seed);
  for(let i=0;i<frac*w*h;i++){
    const u=x+r()*w,v=y+r()*h,L=.3+r()**4*3;
    g.fillStyle=i%4?'rgba(23,40,53,.12)':'rgba(255,251,219,.37)';
    g.fillRect(u,v,L,.28+.87*r());
  }
  const p=new Path2D();
  for(let k=0;k<h;k+=2.1+r()*.58){
    p.moveTo(x,y+k);p.bezierCurveTo(x+w*.25,y+k+2,x+w*.63,y+k-2,x+w,y+k+1);
  }
  stroke(g,p,'rgba(255,250,213,.11)',.58);
}
function radial(g,x,y,r,...stops){
  const v=g.createRadialGradient(x,y,0,x,y,r);
  stops.forEach((k,i)=>Array.isArray(k)?v.addColorStop(k[0],k[1]):v.addColorStop(i/(stops.length-1),k));
  return v
}
// A botanical vocabulary shared by the glaze, fracture fragments and hindwings.
function leaf(g,P,x,y,a,L,w,f=0){
  at(g,x,y,a,L/100,w/20,()=>{
    const l=path('M0 0 C19 -10 42 -20 70 -12 Q88 -6 105 -6 C85 3 67 16 46 14 Q17 13 0 0Z');
    ink(g,l,grad(g,8,-15,67,18,f?P.light:P.blue,f?'#AECDCA':P.bone,f?P.gold:'#376F86'),f?P.bone:P.ink,1.7);
    clip(g,l,()=>{
      for(let j=1;j<=12;j++){
        const t=j/13;
        for(const side of [-1,1]){
          const fn=bez([6+74*t,1-t*5],[20+68*t,side*5-1],[21+70*t,side*12],[35+64*t,side*21]);
          follow(g,fn,f?A(P.blue,.74):A(P.linen,.56),.8,12)
        }
      }
      follow(g,bez([0,0],[46,5],[78,-9],[104,-6]),f?P.blue:P.linen,1.35,24)
    })
  })
}
function peony(g,P,x,y,rad,theta,inverse=0,seed=494){
  const r=rand(seed);
  at(g,x,y,theta,rad/100,rad/100,()=>{
    for(const [num,size,rot] of [[12,1,0],[9,.72,.38],[6,.45,.65]]){
      for(let j=0;j<num;j++){
        const a=rot+TAU*j/num+.07*r(),L=size*(.89+.18*r()),W=size*(12/num)*(.92+.18*r());
        at(g,0,0,a,W,L,()=>{
          const flower=path('M0 -7 C-6 -34 -45 -52 -30 -82 Q-25 -95 -12 -92 Q-6 -107 8 -98 Q22 -102 24 -88 C49 -74 16 -42 0 -7Z');
          const pale=(size===.72)!==!!inverse;
          const fill=pale?grad(g,0,-98,0,-20,P.light,P.linen,'#8FB9BB',P.blue):
            grad(g,0,-98,0,-23,'#3B7B9A',P.blue,P.bone,P.ink);
          ink(g,flower,fill,pale?P.bone:P.linen,1.85);
          clip(g,flower,()=>{
            for(let k=-7;k<=7;k++){
              const tx=k*4.2,fn=bez([1,-13],[k*.5,-37],[tx*1.35,-63],[tx,-98+abs(k)*1.1]);
              ribbon(g,fn,t=>(.3+sin(t*PI)*.76),pale?A(P.blue,.83):A(P.linen,.70),20)
            }
            stroke(g,flower,pale?A(P.blue,.6):A(P.light,.69),4);
            stroke(g,flower,pale?P.linen:P.blue,2);
          })
        })
      }
    }
    dots(g,0,0,19,P.bone);
    for(let j=0;j<18;j++){
      const a=TAU*j/18,d=20+r()*13;
      line(g,3*cos(a),3*sin(a),d*cos(a),d*sin(a),P.light,1.1);
      dustGold(g,d*cos(a),d*sin(a),2.25,P)
    }
    for(let j=0;j<10;j++)dustGold(g,11*cos(j*TAU/10),11*sin(j*TAU/10),3.1,P);
    dustGold(g,0,0,6.8,P);
  })
}
function rosette(g,P,x,y,r,a=0,inverse=false){
  at(g,x,y,a,r/25,r/25,()=>{
    for(let i=0;i<6;i++)at(g,0,0,i*PI/3,1,1,()=>{
      ink(g,'M0 0 C-19 -14 -8 -29 0 -23 C11 -28 18 -11 0 0Z',inverse?P.linen:P.blue,inverse?P.blue:P.linen,1.4);
      for(let k=-1;k<=1;k++)line(g,0,-2,k*5,-18,inverse?P.blue:P.linen,.95);
    });
    dustGold(g,0,0,5,P);
  })
}
function texture(bb,scale,paint){
  const [x,y,w,h]=bb;
  const image=surface(w*scale,h*scale,(g)=>{
    g.scale(scale,scale);g.translate(-x,-y);paint(g);
  });
  return {image,bb,scale}
}
function blit(g,tex){g.drawImage(tex.image,...tex.bb)}
const CUP=[-305,-233,748,457];
const BODY='M-286 -151 C-276 -74 -268 8 -228 71 C-202 110 -161 141 -111 155 Q-96 160 -97 169 L-99 177 Q-101 183 -116 185 Q-121 200 -94 204 Q0 223 94 204 Q121 200 116 185 Q101 183 99 177 L97 169 Q96 160 111 155 C161 141 202 110 228 71 C268 8 276 -74 286 -151 C279 -59 -275 -59 -286 -151Z';
const HANDLE='M251 -85 C276 -121 311 -140 354 -134 C406 -127 432 -95 425 -50 C417 4 360 28 307 52 C278 65 274 98 235 103 Q205 109 199 91 L222 38 Q244 58 274 23 C296 1 340 -3 366 -41 C381 -63 374 -92 348 -94 Q309 -103 276 -52 Q255 -49 251 -85Z';
function cupMask(){
  const p=new Path2D(BODY);p.addPath(path(HANDLE));
  const rim=new Path2D();rim.ellipse(0,-151,286,69,0,0,TAU);p.addPath(rim);
  return p
}
function cupArt(P){
  return texture(CUP,2,g=>{
    const handle=path(HANDLE);
    ink(g,handle,grad(g,265,-119,367,61,'#9DB9C2',P.light,P.linen,'#6D8A9D',P.blue),P.ink,3);
    clip(g,handle,()=>{
      stroke(g,handle,'#CBB894',11);stroke(g,handle,P.bone,6.2);stroke(g,handle,P.gold,3.4);
      const loop=path('M263 -61 Q301 -137 366 -113 C413 -102 420 -38 367 -5 C330 18 279 35 265 65 Q249 90 218 77');
      stroke(g,loop,P.light,21);stroke(g,loop,P.blue,13);stroke(g,loop,P.gold,6.4);
      stroke(g,loop,P.bone,4.7);stroke(g,loop,P.light,1.1);
      rails(g,bez([282,-88],[380,-178],[463,-53],[358,12]),6,3,A(P.light,.98),.92,.5);
      for(let k=0;k<5;k++)leaf(g,P,387-k*14,1+8.7*k,2.76-k*.09,23,5.8,k%2);
      rosette(g,P,375,-106,13,.3,true);
      stain(g,389,-92,6,17,-.7,P.light,.82)
    });
    const bowl=path(BODY);
    ink(g,bowl,grad(g,-286,0,286,13,[0,'#6D97A9'],[.046,'#B9CED0'],[.15,'#E5E3CF'],[.32,P.light],[.55,P.linen],[.76,'#C5CFC7'],[.905,'#83A4AF'],[1,'#ADC5C1']),P.ink,3.8);
    clip(g,bowl,()=>{
      const bodyArc=(x,r=288,h=68,dx=-151)=>dx+h*sqrt(max(0,1-(x/r)**2));
      function band(d,col,w,r=288,h=68){
        const fn=t=>[r*(2*t-1),bodyArc(r*(2*t-1),r,h,d-151)];
        follow(g,fn,col,w,120)
      }
      // Underglaze shadows follow the lower curvature of the porcelain.
      g.fillStyle=grad(g,0,24,0,180,A(P.blue,0),A(P.blue,.08),A(P.blue,.28),A(P.bone,.7));
      g.fillRect(-290,24,580,146);
      for(const side of [-1,1])at(g,0,0,0,side,1,()=>{
        const tendril=path('M-12 73 C55 130 117 50 164 47 C234 42 243 -20 205 -26 C175 -31 166 -3 184 3 Q197 7 193 -5 M59 72 C127 54 104 -17 142 -39 M114 71 C187 86 205 77 242 20 M133 20 C177 23 150 57 196 61 M173 13 C214 -12 256 5 252 -59');
        stroke(g,tendril,P.bone,6.5);stroke(g,tendril,P.glaze,2.7);stroke(g,tendril,P.light,.79);
        for(const arr of [[80,83,-.4,60,16],[100,63,-1.05,68,15],[108,59,-2.08,49,10],[138,9,-1.36,45,12],[141,22,-.24,49,10],[102,87,.06,69,12],[125,81,.57,54,10],[149,51,-.26,45,10],[215,61,-.9,55,12],[221,-9,-1.3,50,13],[212,-31,-2.89,42,9],[244,-30,-.57,35,8],[58,2,-.66,71,13],[57,-2,-1.28,46,10]])leaf(g,P,...arr);
        rosette(g,P,130,-22,22,.4);rosette(g,P,184,56,20,.4,true);rosette(g,P,210,14,30,-.3);
        for(let j=0;j<4;j++){
          const k=j/4;
          rails(g,bez([21+13*j,105+7*k],[65,128],[163,114],[180-k*29,64-k*8]),4,2.6,A(P.blue,.85),.86,.32);
        }
      });
      peony(g,P,-4,26,91,.11,false);
      // Fine festoons of the projecting rim, in elliptical coordinates.
      band(21,P.bone,36);band(22,P.light,27);band(22,P.blue,24);
      for(let i=-13;i<=13;i++){
        const a=i*PI/28,x=282*sin(a),y=bodyArc(x)+21;
        at(g,x,y,atan2(-68*sin(a),288*cos(a)),.16+.84*cos(a),1,()=>{
          ink(g,'M-16 -8 Q-6 -8 0 4 Q7 -8 16 -8 Q11 -2 0 11 Q-11 -2 -16 -8Z',P.linen);
          ink(g,'M-9 -6 L0 -15 L9 -6 L0 1Z',P.bone,P.glaze,1.2);
          dustGold(g,0,-6,1.85,P);dots(g,16,7,1.65,P.glaze)
        })
      }
      for(const [d,c,w] of [[3,P.gold,5],[7,P.light,2],[34,P.gold,3],[36,P.light,1.4],[41,P.blue,2],[46,P.blue,1.3]])band(d,c,w);
      for(let i=0;i<98;i++){
        const a=(i/97-.5)*PI;
        dots(g,281*sin(a),-101+68*cos(a),1.37,P.blue)
      }
      // A narrowing crown of embossed petals at the foot.
      band(273,P.bone,39,211,23);
      for(let i=-7;i<=7;i++){
        const a=i*.21;
        at(g,183*sin(a),109+32*cos(a),-.42*sin(a),max(.12,cos(a)),1,()=>{
          ink(g,'M0 13 Q-22 8 -17 -14 Q-12 -27 0 -38 Q12 -26 17 -14 Q22 8 0 13Z',P.blue,P.linen,2);
          for(let j=1;j<4;j++){
            const k=16-j*3.5;
            stroke(g,'M0 9 Q'+(-k*2)+' -3 0 '+(-36+j*5)+' Q'+(k*2)+' -3 0 9Z',j===1?P.gold:P.glaze,1.1);
          }
        })
      }
      band(287,P.gold,3,189,21);
      g.fillStyle=grad(g,-123,0,119,0,P.blue,P.linen,P.light,P.linen,'#80A1AC',P.blue);g.fillRect(-130,161,260,64);
      for(const [y,c,w] of [[143,P.blue,13],[151,P.gold,2.3],[156,P.bone,3],[163,P.light,3],[169,P.blue,2],[177,P.gold,7],[179,P.light,2],[182,P.bone,3],[187,P.blue,9],[191,P.light,2],[193,P.gold,2.4]])band(y+151,c,w,140,19);
      // The glaze catches light before and after the pattern was fired.
      stain(g,-133,-14,46,154,-.26,'#FFFFFF',.23);stain(g,-165,-22,6,102,-.28,P.light,.35);
      stain(g,253,-41,21,112,.36,P.light,.3);stain(g,17,97,190,70,0,P.light,.12);
      silkyGrain(g,CUP,264);
      // Lateral absorption and a bounced blue edge on the convex bowl.
      g.fillStyle=grad(g,-278,-55,278,24,[0,A(P.bone,.36)],[.075,A(P.blue,.09)],[.24,A(P.light,.018)],[.5,A(P.light,.008)],[.76,A(P.blue,.08)],[.91,A(P.bone,.34)],[1,A(P.glaze,.16)]);
      g.fillRect(...CUP);
      g.fillStyle=grad(g,0,-80,0,165,[0,A(P.ink,.16)],[.19,A(P.ink,0)],[.59,A(P.ink,.007)],[1,A(P.ink,.24)]);
      g.fillRect(...CUP);
      for(const [side,c] of [[1,P.glaze],[-1,P.light]]){
        const v=bez([side*277,-145],[side*255,19],[side*226,91],[side*102,151]);
        rails(g,v,11,2.2,A(c,.37),.86,.55,side,46)
      }
      stroke(g,bowl,A(P.blue,.75),5);stroke(g,bowl,P.linen,1.9)
    });
    // The lip masks both ends of the field on the outer bowl.
    oval(g,0,-151,286,69,P.linen,0,P.ink,3.8);
    oval(g,0,-151,284,68,P.light,0,P.gold,4);
    const lip=oval(g,0,-151,275,60,grad(g,0,-211,0,-87,'#7192A5','#B5CBCA','#E2E2CF',P.light),0,P.blue,3.4);
    clip(g,lip,()=>{
      stain(g,143,-174,154,67,-.14,P.bone,.45);
      stain(g,216,-134,115,74,-.25,P.blue,.21);
      stain(g,-133,-162,97,58,.02,P.light,.54);
      for(const [offset,c,w] of [[9,P.linen,2],[12,P.blue,4],[18,P.blue,1.1],[21,P.gold,1.75]]){
        oval(g,0,-151+offset,276,60,null,0,c,w)
      }
      for(let k=0;k<65;k++){
        const a=(k/64-.5)*PI;
        oval(g,272*sin(a),-125-60*cos(a),1.55,1.15,P.blue)
      }
      at(g,-103,-137,.12,1,.53,()=>{
        leaf(g,P,12,0,-.36,67,18);leaf(g,P,-17,4,-2.86,54,15);
        rosette(g,P,0,-10,36,.12)
      });
      g.fillStyle=grad(g,-15,-210,2,-85,A(P.ink,.25),A(P.blue,.056),A(P.light,.24),A(P.light,.04));
      g.fillRect(...CUP);
      silkyGrain(g,CUP,88,.045);
      stroke(g,lip,P.blue,4)
    });
    for(const [y,r1,r2,c,w] of [[-151,278,63,P.light,3.4],[-151,281,64,P.gold,1.9],[-151,286,68,P.ochre,1.4]]){
      oval(g,0,y,r1,r2,null,0,c,w)
    }
    follow(g,t=>[-283*cos(t*PI),-151+68*sin(t*PI)],P.light,3.2,68,.035,.64);
    follow(g,t=>[-284*cos(t*PI),-151+65*sin(t*PI)],P.gold,1.63,68,.11,.95)
  })
}


// Wing outlines and vein tracks are lists of cubic runs, in material space.
// Each hindwing can rotate independently underneath the forewing.
const FO=[[3,14],
 [12,-68,70,-191,197,-257],[275,-299,421,-363,467,-341],
 [490,-327,465,-237,442,-208],[453,-188,442,-159,418,-148],
 [431,-126,414,-104,388,-93],[396,-70,374,-48,347,-44],
 [345,-20,323,-5,296,0],[288,23,257,32,233,34],
 [209,51,184,52,165,48],[128,59,57,40,3,14]];
const HI=[[4,-9],
 [118,-38,257,-52,324,-22],[371,-1,365,45,331,68],
 [352,93,334,122,301,132],[305,154,289,178,264,188],
 [254,227,279,298,307,342],[273,330,232,266,221,232],
 [217,254,191,265,177,251],[151,286,119,277,104,252],
 [78,257,46,230,52,205],[25,192,16,164,22,140],
 [6,123,0,84,4,-9]];
const FORE=[-10,-366,502,442],HIND=[-14,-78,400,444];
function convert(runs){
  const p=new Path2D(),pts=[runs[0]],curves=[];
  p.moveTo(...runs[0]);
  for(let i=1;i<runs.length;i++){
    const b=runs[i],a=pts[pts.length-1];
    p.bezierCurveTo(...b);
    const fn=bez(a,b.slice(0,2),b.slice(2,4),b.slice(4,6));
    curves.push(fn);
    const steps=16+Math.floor(hypot(b[4]-a[0],b[5]-a[1])/7);
    for(let j=1;j<=steps;j++)pts.push(fn(j/steps));
  }
  p.closePath();return {p,pts,curves};
}
const outline=[convert(FO),convert(HI)];
// Teardrop scales are woven from a family of curved ribs, not tiled stars.
function scaleCell(g,P,start,cp,d,span,seed,kind,mark){
  const r=rand(3848+seed);
  const axis=bez(start,cp[0],cp[1],d);
  const shape=t=>pow(max(0,sin(PI*pow(t,1.83))),.52)*span;
  const mid=axis(.54);
  const dark=kind===1;
  const fill=dark?grad(g,...start,...d,P.bone,'#21547C','#558FA8','#93BFC1'):
    grad(g,...start,...d,P.blue,'#75ADBB','#CEDBC9',P.linen,P.light);
  if(!mark){
    ribbon(g,axis,t=>shape(t)+5,P.ink,48);
    ribbon(g,axis,t=>shape(t)+2,kind===2?P.gold:P.glaze,48);
    ribbon(g,axis,t=>shape(t),fill,48);
  }
  const offset=(t,k)=>{
    const [x,y]=axis(t),a=axis(t-.001),b=axis(t+.001);
    const u=atan2(b[1]-a[1],b[0]-a[0]),w=shape(t)*k;
    return [x-sin(u)*w,y+cos(u)*w]
  }
  if(!mark){
    for(let j=0;j<16;j++){
      const s=(r()-.5)*.92, l=.11+r()**1.2*.75;
      ribbon(g,t=>offset(.04+t*l,s*(1-.12*sin(t*PI))),t=>1.38*(1-t)+.16,dark?A(P.linen,.58):A(P.blue,.53),20)
    }
    for(let j=0;j<95;j++){
      const t=.56+r()*.417,k=(r()-.5)*.89;
      const [x,y]=offset(t,k);
      dots(g,x,y,.23+r()**3*1.28,r()>.45?A(P.light,.66):A(P.blue,.33))
    }
    if(!dark){
      const a=axis(.42),b=axis(.87);
      const fn=t=>offset(.1+.83*t,.11*sin(t*PI));
      ribbon(g,fn,t=>.6+1.8*(1-t),P.blue,32);
      for(let j=0;j<6;j++){
        const l=.24+j*.092;
        for(const side of [-1,1])follow(g,t=>offset(l+t*.15,.095*sin((l-.1)*PI/.83)+side*.34*t),A(P.blue,.46),.75,10)
      }
    }
  }else{
    for(const s of [-1,1]){
      for(let j=0;j<4;j++){
        const o=.458-.049*j;
        follow(g,t=>offset(t,o*s),j===1?P.light:A(P.linen,.78),.83,29,.075+.031*j,.985-.015*j)
      }
    }
    for(let j=0;j<6;j++)follow(g,t=>offset(.049+t*(.64+.035*j),(.043*j-.153)*sin(t*PI)),A(P.light,.8),.92,26)
  }
}
const cells=[
 [
  [[11,2],[[40,-104],[109,-223]],[242,-268],36,1],
  [[18,5],[[47,-117],[249,-282]],[395,-295],50,0],
  [[25,8],[[120,-138],[324,-268]],[411,-250],47,2],
  [[21,9],[[140,-116],[349,-230]],[389,-186],52,0],
  [[27,12],[[111,-72],[302,-174]],[358,-127],48,1],
  [[23,14],[[138,-51],[274,-115]],[331,-81],46,0],
  [[22,15],[[132,-31],[249,-70]],[286,-34],39,2],
  [[27,15],[[103,0],[207,-30]],[232,0],37,0],
  [[19,19],[[83,16],[134,5]],[170,27],26,1]
 ],
 [
  [[14,14],[[94,13],[229,-12]],[310,22],60,1],
  [[9,15],[[85,37],[253,8]],[296,75],50,0],
  [[8,16],[[83,51],[230,57]],[262,122],54,0],
  [[10,18],[[52,70],[198,79]],[228,181],69,1],
  [[12,23],[[63,86],[159,104]],[183,215],64,0],
  [[11,22],[[38,104],[108,128]],[128,234],61,2],
  [[10,17],[[21,89],[63,136]],[81,199],42,0],
  [[10,31],[[12,75],[21,131]],[44,148],18,1]
 ]
];
function eye(g,P,x,y,r,angle,wide=1){
  at(g,x,y,angle,r/37,r/37*wide,()=>{
    const shell=path('M-47 0 C-20 -48 36 -42 39 -4 C43 35 0 45 -47 0Z');
    ink(g,shell,P.bone,P.gold,3);
    stroke(g,shell,P.light,.85);
    oval(g,-1,0,32,27,P.light,0,P.glaze,2.1);
    oval(g,2,0,27,24,grad(g,5,-24,6,24,P.glaze,P.blue,P.bone),0,P.ochre,1.35);
    oval(g,3,1,20,18,P.bone,0,P.gold,2.2);
    for(let i=0;i<24;i++){
      const a=i*TAU/24;
      line(g,3+18*cos(a),1+16*sin(a),3+23*cos(a),1+21*sin(a),A(P.linen,.65),.85)
    }
    rosette(g,P,4,0,13,.3,true);dustGold(g,-5,-9,4.25,P);
  })
}
function wing(P,id,mark){
  const fore=!id,{p,curves}=outline[id],bb=fore?FORE:HIND;
  return texture(bb,2,g=>{
    if(!mark){
      ink(g,p,grad(g,0,0,fore?456:267,fore?-323:266,P.bone,'#306986',P.bone,'#071933','#225174'),P.ink,3);
    }
    clip(g,p,()=>{
      cells[id].forEach(([a,b,d,w,kind],i)=>scaleCell(g,P,a,b,d,w,13*id+i,kind,mark));
      if(!mark){
        if(fore){
          for(const [x,y,r,a] of [[261,-259,16,-.63],[305,-275,12,-.48],[349,-294,10,-.37],[394,-310,8,-.31]])leaf(g,P,x,y,a,r*2,r*.66,1);
          eye(g,P,426,-288,28,-1.05,.83);
          for(const [x,y,l,w,a] of [[420,-212,24,8,-1.1],[394,-158,20,7,-1],[366,-106,18,7,-.88],[328,-57,20,7,-.75],[282,-14,17,7,-.53],[226,18,14,5,-.27],[173,36,10,4,-.25]]){
            oval(g,x,y,l,w,P.linen,a,P.gold,1.3);
            oval(g,x+2,y,l*.69,w*.56,P.glaze,a);
            dots(g,x-1,y,w*.51,P.light)
          }
          // A spray from the same porcelain stencil as the cup.
          const twig=path('M74 -66 C121 -117 191 -139 247 -164 Q301 -189 318 -239 M151 -116 Q170 -153 215 -174 M219 -153 Q261 -148 271 -164');
          stroke(g,twig,P.bone,6);stroke(g,twig,P.light,2.3);
          for(const arr of [[150,-113,-1.10,57,14],[184,-137,-.2,47,13],[243,-163,-1.24,58,13],[273,-186,-.18,41,12],[296,-206,-1.43,52,13],[200,-154,-.84,49,12]])leaf(g,P,...arr);
          rosette(g,P,217,-148,29,.6,true);
          rosette(g,P,307,-220,22,.9,true);
          rosette(g,P,152,-113,13,.44,false);
          eye(g,P,353,-130,23,-.60,.77);
        }else{
          const branch=path('M25 33 Q117 79 144 114 Q194 173 225 173 Q259 172 281 116 M166 132 Q115 185 94 163 M165 116 Q224 86 240 106');
          stroke(g,branch,P.bone,5.8);stroke(g,branch,P.linen,1.6);
          for(const arr of [[107,86,1.66,63,15],[143,113,1.07,86,18],[158,114,-.8,97,19],[195,96,.13,64,15],[180,146,1.23,53,14],[157,153,2.32,63,15],[119,153,2.8,49,12]])leaf(g,P,...arr);
          peony(g,P,154,113,63,.6,false);
          eye(g,P,230,169,36,.73,.88);
          for(const [x,y,r] of [[309,51,13],[299,103,10],[268,149,9],[191,230,12],[143,252,10],[87,224,10],[54,183,7]]){
            rosette(g,P,x,y,r,.28,true)
          }
          const tail=bez([238,184],[236,240],[278,314],[307,342]);
          ribbon(g,tail,t=>19*pow(1-t,.72),P.gold);
          ribbon(g,tail,t=>14*pow(1-t,.8),P.light);
          ribbon(g,tail,t=>7*(1-t),P.blue)
        }
        stroke(g,p,P.ink,13.5);stroke(g,p,P.gold,8);stroke(g,p,P.light,4);
        stroke(g,p,P.bone,2.1);
        silkyGrain(g,bb,3429+id,.08);
      }else{
        // Pale yarn doubles back round the scallops, pinched into blue veins.
        const edge=C.track(outline[id].pts);
        for(const [off,w] of [[6.6,.97],[9.1,.77],[12,1.48],[16.2,.7]]){
          follow(g,t=>{const z=edge.at(t,off);return [z.x,z.y]},P.linen,w,400)
        }
        for(let j=0;j<edge.length;j+=5.9){
          const a=edge.at(j/edge.length,13.5);
          oval(g,a.x,a.y,1.67,.92,P.light,a.angle)
        }
        const leading=fore?[0,1]:[0,3,4,5];
        for(const i of leading)rails(g,curves[i],10,3.4,A(P.light,.86),1,.75,i*10);
        for(let i=2;i<curves.length;i++){
          const fn=curves[i],q=fn(.52);
          const length=fore?19:18;
          for(let j=0;j<5;j++){
            const a=xy(q,[6,9],.14+j*.013);
            const b=xy(fn(.01),[7,11],.034+j*.012);
            const d=xy(fn(.98),[7,11],.045+j*.011);
            const h=xy(q,[2,3],-.013+j*.01);
            follow(g,bez(b,h,h,d),P.light,1,14)
          }
        }
        const root=fore?[[11,17],[32,-14],[99,-68],[189,-127]]:
                       [[15,27],[34,58],[66,104],[110,162]];
        rails(g,bez(...root),10,2.56,P.linen,1.22,1.35,41);
        // Lift the embroidery threads over the flower heads, then turn back
        // underneath. Their varnished centres remain readable at video scale.
        g.save();g.globalCompositeOperation='destination-out';
        const reserves=fore?[[217,-148,32],[307,-220,25],[152,-113,16],[426,-289,30],[351,-129,23]]:
           [[154,113,71],[230,169,39],[298,103,13],[191,230,16],[143,252,12],[87,224,11]];
        for(const [x,y,r] of reserves){
          const fade=radial(g,x,y,r,[0,'#FFFFFFFF'],[.82,'#FFFFFFF5'],[1,'#FFFFFF00']);
          dots(g,x,y,r,fade)
        }
        g.restore()
      }
    });
  })
}
const TRUNK=[-34,-118,68,300];
function trunk(P){
  return texture(TRUNK,2.6,g=>{
    const shape=path('M-8 2 C-17 72 -13 135 0 166 C14 138 17 75 9 2Z');
    ink(g,shape,grad(g,-17,0,14,0,P.gold,P.bone,P.blue,P.ink,P.gold),P.linen,1.6);
    clip(g,shape,()=>{
      for(let j=0;j<11;j++){
        const y=26+j*12.5;
        stroke(g,'M-15 '+y+' Q0 '+(y+12)+' 15 '+y,P.gold,2.8);
        stroke(g,'M-15 '+(y-2)+' Q0 '+(y+10)+' 15 '+(y-2),P.linen,.92);
        dots(g,-4,y+1,1.5,P.light)
      }
      rails(g,bez([-3,1],[-9,41],[-9,103],[0,165]),6,2,A(P.linen,.62),.81,.65)
    });
    oval(g,0,-24,19,49,grad(g,-19,-12,21,-15,P.gold,P.bone,P.glaze,P.bone,P.ink),0,P.gold,2.4);
    for(const s of [-1,1])at(g,0,0,0,s,1,()=>{
      for(let j=0;j<11;j++){
        const fn=bez([4,-61+j*6],[13,-67+j*6],[16,-54+j*6],[16-j*.25,-43+j*6]);
        follow(g,fn,j%2===0?P.gold:P.linen,1.08,12)
      }
      leaf(g,P,1,-65,1.37,66,9,1);
      oval(g,12,-78,7,11,P.ink,.27,P.linen,1.25);
      dots(g,13,-81,2.9,P.light)
    });
    oval(g,0,-81,13,14,grad(g,-9,-92,8,-64,P.gold,P.blue,P.ink),0,P.gold,1.7);
    rosette(g,P,0,-83,8,.31,true);
    dustGold(g,0,-55,7.5,P);dustGold(g,0,17,5.2,P)
  })
}


// Deterministic blue-noise nuclei. The two tessellations are joined once by
// weighted transport. Every chip then owns one fracture patch and one scale.
function distribute(tex,count,seed,pins=[]){
  const [x,y,w,h]=tex.bb,r=rand(seed),pts=pins.slice(),ctx=tex.image.getContext('2d');
  const a=ctx.getImageData(0,0,tex.image.width,tex.image.height).data,sw=tex.image.width;
  while(pts.length<count){
    let best=-1,p;
    for(let k=0;k<16;k++){
      let X,Y;
      do{X=w*r();Y=h*r()}
      while(a[4*(Math.floor(X*tex.scale)+sw*Math.floor(Y*tex.scale))+3]<200);
      X+=x;Y+=y;
      let d=1200;
      for(const q of pts)d=min(d,hypot(q[0]-X,q[1]-Y));
      if(d>best){best=d;p=[X,Y]}
    }
    pts.push(p)
  }
  return pts
}
function cut(points,bb){
  const [u,v,w,h]=bb;
  return points.map(([x,y],i)=>{
    let vertices=[[u,v],[u+w,v],[u+w,v+h],[u,v+h]];
    for(let j=0;j<points.length;j++)if(j!==i){
      const [X,Y]=points[j],nx=X-x,ny=Y-y,k=(x+X)*nx*.5+(y+Y)*ny*.5;
      const test=p=>p[0]*nx+p[1]*ny-k;
      const newer=[];
      for(let t=0;t<vertices.length;t++){
        const a=vertices[t],b=vertices[(t+1)%vertices.length],da=test(a),db=test(b);
        if(da<0)newer.push(a);
        if((da<0)!==(db<0))newer.push(xy(a,b,da/(da-db)))
      }
      vertices=newer;
    }
    const path=new Path2D(),pts=[],jag=(a,b)=>{
      const dx=b[0]-a[0],dy=b[1]-a[1],d=hypot(dx,dy);
      if(d<28)return [];
      // Use an edge key common to the two sides, including reverse traversal.
      const key=Math.round((a[0]+b[0])*8)+'e'+Math.round((a[1]+b[1])*8);
      const r=rand(key),sign=dx<-.001||(abs(dx)<.001&&dy<0)?-1:1,amp=min(8,.115*d);
      const result=[];
      for(const t of [.28,.52,.68]){
        const f=t+r()*.075,l=amp*(r()-.5)*2;
        const c=xy(a,b,sign>0?f:1-f);
        result.push([c[0]-dy/d*sign*l,c[1]+dx/d*sign*l])
      }
      return sign>0?result:result.reverse()
    };
    vertices.forEach((a,j)=>{
      const b=vertices[(j+1)%vertices.length];
      pts.push(a,...jag(a,b))
    });
    path.moveTo(...pts[0]);
    for(const pt of pts.slice(1))path.lineTo(...pt);
    path.closePath();
    const U=pts.map(z=>z[0]),V=pts.map(z=>z[1]);
    const x0=Math.floor(min(...U))-2,y0=Math.floor(min(...V))-2;
    return {path,pts,x,y,bb:[x0,y0,Math.ceil(max(...U))-x0+2,Math.ceil(max(...V))-y0+2]}
  })
}
function chip(tex,cell){
  const {x,y,bb,path:p}=cell;
  const cap=texture(bb,1.45,g=>{
    clip(g,p,()=>blit(g,tex));
    g.globalCompositeOperation='source-atop';
    stroke(g,p,'#6F5747',4);stroke(g,p,'#F7D799',2.75);stroke(g,p,'#FFF6D7',1.36)
  });
  const seam=texture(bb,1.3,g=>{
    blit(g,cap);g.globalCompositeOperation='source-in';
    stroke(g,p,'#FFF6B8',4.3)
  });
  const side=texture(bb,1,g=>{
    blit(g,cap);
    g.globalCompositeOperation='source-in';
    g.fillStyle=grad(g,bb[0],bb[1],bb[0]+bb[2],bb[1]+bb[3],'#C0B59F','#829AA5','#C9B188','#704938');
    g.fillRect(...bb)
  });
  // Deduce mass and centre from the actual opaque area of the irregular tile.
  const data=side.image.getContext('2d').getImageData(0,0,bb[2],bb[3]).data;
  let n=0,cx=0,cy=0;
  for(let j=0;j<bb[3];j+=2)for(let i=0;i<bb[2];i+=2)if(data[(i+j*bb[2])*4+3]>70){n++;cx+=i;cy+=j}
  return {...cell,cap,side,seam,x:n?bb[0]+cx/n:x,y:n?bb[1]+cy/n:y,mass:max(2,n*4)}
}
const hCount=14,fCount=23;
function fracture(P,cup,wings,body){
  const wingSeeds=[
    distribute(wings[0],fCount,135,[[40,-25],[451,-307],[104,-142],[345,-226]]),
    distribute(wings[1],hCount,225,[[42,63],[244,237],[285,308],[224,148]])];
  const dst=[];
  for(const id of [0,1]){
    const tex=wings[id],plates=cut(wingSeeds[id],tex.bb).map(c=>chip(tex,c));
    for(const s of [-1,1])for(const p of plates)dst.push({...p,id,s})
  }
  for(const cell of cut([[0,-79],[0,-34],[0,21],[0,79],[0,139]],body.bb)){
    dst.push({...chip(body,cell),id:2,s:1})
  }
  const src=cut(distribute(cup,dst.length,819,[[89,192],[-56,185],[306,-101],[406,-61],[314,23],[-226,-146],[24,-97]]),CUP).map(c=>chip(cup,c));
  // Match by relative area, horizontal side and latitude. Local swaps
  // preserve a unique source for every destination.
  const score=(i,j)=>{
    const a=src[i],b=dst[j];
    return .65*((a.x-21)/316-b.s*b.x/390)**2+.25*(a.y/225-b.y/282)**2+.45*Math.log(b.mass/a.mass)**2
  }
  const idx=src.map((_,i)=>i);
  for(let k=0;k<9;k++)for(let i=0;i<src.length;i++)for(let j=i+1;j<src.length;j++){
    if(score(i,idx[i])+score(j,idx[j])>score(i,idx[j])+score(j,idx[i]))[idx[i],idx[j]]=[idx[j],idx[i]]
  }
  const r=rand('sprung from the foot');
  return src.map((a,i)=>{
    const b=dst[idx[i]],s=b.id===2?(i%2?-1:1):b.s;
    const distance=hypot(a.x-87,a.y-194),radius=hypot(b.x,b.y);
    const extent=sat(radius/460);
    const v=1+r()*2;
    return {
      a,b,i,s,extent,radius,
      start:62+3.1*sat(distance/525),
      end:(b.id===2?141:145+extent*21)+r()*11,
      spin:(r()>.5?1:-1)*(1+Math.floor(r()*1.24))*TAU,
      turns:1+2*Math.floor(v-.58),axis:TAU*r(),
      x0:(r()-.5)*360+s*(77+253*extent),
      y0:344+r()*492-(b.id===0?95:0),
      zd:(r()-.38)*410,
      toss:(r()-.5)*200,
      energy:.4+r()*.6,
      flash:r(),phase:r()*TAU
    }
  })
}
// Physical frame times. Before contact the heel remains a fixed point on the cup.
const floor=1002,impact=60,heel=[98,202];
function cupPose(F){
  const u=sat(F/impact),tilt=lerp(-.245,.257,pow(u,1.77))+.046*sin(u*TAU);
  const scale=1.175-.093*ss(0,46,F)-.238*ss(22,61,F);
  const x=523+21*u+8*sin(PI*u),dx=scale*(heel[0]*cos(tilt)-heel[1]*sin(tilt)),dy=scale*(heel[0]*sin(tilt)+heel[1]*cos(tilt));
  const target=floor-dy;
  const y=417-35*sin(u*PI)+u*17+(target-434)*pow(u,3.95);
  return {x,y,tilt,scale,heel:[x+dx,y+dy],gap:floor-y-dy}
}
const contact=cupPose(60);
function spin2(x,y,a){return [x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)]}
function cupPoint(u,v,F=impact){
  const d=cupPose(F),a=spin2(u*d.scale,v*d.scale,d.tilt);
  return [d.x+a[0],d.y+a[1]]
}
// Non-uniform beat intervals. The distal sections of a wing feel the stroke later.
const strokes=[164,187,208,228,253,278,300];
function phaseOf(F){
  let i=0;
  while(i<strokes.length-2&&F>strokes[i+1])i++;
  return (i+(F-strokes[i])/(strokes[i+1]-strokes[i]))*TAU
}
function bend(F,id,s,x=0){
  const active=ss(167,188,F),lag=(id?.115:0)+x/490*.097,cycle=phaseOf(F)-lag*TAU;
  const swing=pow((1-cos(cycle))*.5,1.37);
  const amplitude=1.27+.105*sin(.073*F)+.05*s*sin(.061*F);
  return lerp(.18+.04*id,-.17+amplitude*swing+.09*sin(cycle),active);
}
function butterfly(F){
  const fly=ss(161,190,F),q=phaseOf(F),c=ss(154,300,F);
  const x=592+fly*(73*sin((F-170)*.047)+24*sin((F-166)*.081))+103*ss(274,300,F);
  const y=653-103*ss(151,263,F)+fly*(23*sin(q-.28)+31*sin(F*.055-1.1))+27*ss(257,300,F);
  const scale=.813+.024*ss(133,170,F)+.121*ss(183,222,F)-.18*ss(218,252,F)+.257*ss(251,300,F);
  const roll=-.052+fly*(.105*sin((F-166)*.082)+.13*cos((F-180)*.047))-.117*ss(279,300,F);
  const yaw=fly*(.26*sin(.059*(F-166))+.063*sin(q+.21));
  const pitch=.045+fly*(.24+.14*sin(q-.15)+.12*sin(F*.049));
  return {x,y,scale,roll,yaw,pitch,q,fly,c}
}
function cameraVector(view,x,y,z){
  const {scale:k,roll:r,yaw:a,pitch:b}=view;
  const u=x*cos(a)+z*sin(a),v=z*cos(a)-x*sin(a);
  const m=y*cos(b)-v*sin(b),n=v*cos(b)+y*sin(b);
  return [k*(u*cos(r)-m*sin(r)),k*(u*sin(r)+m*cos(r)),n*k]
}
function panel(F,V,id,s){
  const body=id===2,n=body?1:20,dx=body?70:25,envelope=ss(171,201,F);
  const sweep=body?0:envelope*((id?.045:-.048)*sin(V.q-(id?.43:0))+(id?.005:0));
  const vertical=cameraVector(V,-s*sin(sweep),cos(sweep),0);
  let origin=[V.x,V.y,body?23:id?-5:2];
  const rows=[];
  for(let i=0;i<n;i++){
    const a=body?0:bend(F,id,s,(i+.5)*dx),h=cos(a);
    const axis=cameraVector(V,s*h*cos(sweep),h*sin(sweep),sin(a));
    rows.push({axis,origin,vertical,x0:i*dx,a});
    origin=origin.map((v,j)=>v+dx*axis[j])
  }
  const row=x=>rows[sat(Math.floor(x/dx),0,n-1)];
  const point=(x,y)=>{
    const {origin:o,axis:u,vertical:v,x0}=row(x);
    return [o[0]+u[0]*(x-x0)+v[0]*y,o[1]+u[1]*(x-x0)+v[1]*y,o[2]+u[2]*(x-x0)+v[2]*y]
  };
  return {F,V,id,s,body,rows,row,point,depth:point(231,0)[2],dx}
}
function rig(F){
  const V=butterfly(F),panels={};
  for(const s of [-1,1])for(const id of [1,0])panels[id+'/'+s]=panel(F,V,id,s);
  panels['2/1']=panel(F,V,2,1);
  const width=[-1,1].map(s=>panels['0/'+s].rows.reduce((n,r)=>n+cos(r.a)/20,0));
  return {V,panels,span:sat((.5*(width[0]+width[1])-.24)/.76)}
}
function poseShard(h,F,R){
  const {a,b,s,start,end}=h, p=R.panels[b.id+'/'+b.s];
  const [x1,y1]=cupPoint(a.x,a.y);
  const [x2,y2,z2]=p.point(b.x,b.y);
  const [dx,dy,dz]=p.row(b.x).axis,[vx,vy]=p.row(b.x).vertical;
  const u=sat((F-start)/(end-start));
  // Initial impulse grows linearly. The backward control point raises the
  // ceramic in a fan before the cross-current turns it into the two wings.
  const gather=ss(.44,1,u),throwing=1-(1-sat(u/.65))**2.1;
  const lift=1-(1-sat(u/.6))**1.84;
  // The ceramic is kicked by the floor, then two curling currents take over.
  // Reverse the angular sense on either side, turning the outburst inwards.
  const arc=(u-.36)*TAU*.86+h.phase*.56+h.axis*.47;
  const cenX=sat(h.x0+68*h.toss/100,-377,377);
  const spinRadius=(61+75*h.energy)*ss(.045,.29,u);
  const midX=594+cenX+s*spinRadius*sin(arc);
  const midY=h.y0+spinRadius*cos(arc)+52*sin(u*TAU*1.2+h.axis);
  const incomingX=x2+s*(60+h.energy*88)*sin(PI*gather);
  const incomingY=y2-(108+h.toss*.34)*sin(PI*gather);
  let x=lerp(lerp(x1,midX,throwing),incomingX,gather);
  let y=lerp(lerp(y1,midY,lift),incomingY,gather);
  // The outward impulse is measured from the heel rather than the future side.
  const ballistic=sin(PI*sat(u/.49));
  const ximpulse=41*Math.tanh((a.x-42)/90)+h.toss*1.19;
  y-=(59+70*h.energy+96*sat(a.y/205))*ballistic;
  x+=ximpulse*ballistic;
  const z=lerp(h.zd*sin(PI*u),z2,gather);
  const dzf=1+z/1400;
  x=600+(x-600)*lerp(dzf,1,gather);
  y=600+(y-600)*lerp(dzf,1,gather);
  const flight=pow(u,.79+.42*h.flash);
  const turn=ss(0,.96,flight),flip=cos(h.turns*PI*turn);
  const swap=turn>.5; // odd half rotations => a new face only at edge-on
  const patch=swap?b:a;
  const size=lerp(contact.scale,R.V.scale,gather)*dzf*
    (swap?lerp(sqrt(a.mass/b.mass),1,ss(.43,.95,u)):1);
  const zsize=lerp(size,R.V.scale,gather);
  const angle=lerp(contact.tilt,0,ss(.06,.99,u))+h.spin*(1-(1-u)**1.36);
  const roll=lerp(angle-h.spin,R.V.roll,gather);
  const squash=abs(flip);
  const advance=ss(.58,.99,u);
  const ex=lerp(zsize*cos(roll),dx*b.s,advance)*squash;
  const ey=lerp(zsize*sin(roll),dy*b.s,advance)*squash;
  const ux=lerp(-zsize*sin(roll),vx,advance);
  const uy=lerp(zsize*cos(roll),vy,advance);
  const mirror=swap?b.s:1;
  const thick=(1-squash)*5.8*size+sin(PI*u)*1.62;
  return {h,x,y,z,u,flip,patch,ex:ex*mirror,ey:ey*mirror,ux,uy,thick,roll,swap};
}
function drawChip(g,q,P,F){
  const {x,y,patch:t,ex,ey,ux,uy,thick,roll,u,flip,h}=q;
  // This edge is also visible at exactly normal incidence to the face.
  if(abs(flip)<.068){
    const L=sqrt(t.mass)*.53;
    line(g,x-ux*L,y-uy*L,x+ux*L,y+uy*L,P.gold,thick+1.1);
    line(g,x-ux*L-1,y-uy*L,x+ux*L-1,y+uy*L,P.light,1.4)
  }
  if(abs(flip)>.0015){
    for(let j=thick>.8?2:0;j>=0;j--){
      g.save();
      g.transform(ex,ey,ux,uy,x+j*.5*thick*cos(roll),y+j*.5*thick*sin(roll));
      g.translate(-t.x,-t.y);
      if(j)blit(g,t.side);
      else{
        blit(g,t.cap);
        // Each lock briefly warms its rim before the filaments draw tight.
        const heat=exp(-(((F-h.end+1)*.196)**2));
        if(heat>.01){
          g.globalAlpha*=.89*heat;
          blit(g,t.seam)
        }
      }
      g.restore()
    }
  }
  const heat=exp(-(((F-h.end+1)*.184)**2));
  if(heat>.02){
    stain(g,x,y,44+h.flash*36,47,roll,P.gold,.229*heat);
    if(h.flash>.63)glint(g,x-16*ex,y-16*ey,17+8*h.flash,.81*heat,roll)
  }
  const flicker=pow(max(0,1-abs(flip+.06)/.49),5)*sin(u*PI);
  if(flicker>.02)glint(g,x-uy*15,y+ux*15,11+22*h.flash,flicker,roll)
}


// Motor and textile finish. Each narrow strip uses integrated root-to-tip
// dihedral, sharing its first rail with the previous strip.
function mapWing(g,W,tex){
  const {rows,dx}=W,[x,y,w,h]=tex.bb;
  for(let j=0;j<rows.length;j++){
    const {origin:o,axis:u,vertical:v,x0}=rows[j];
    const l=j?x0-.61:x,r=min(x+w,x0+dx+.61);
    if(r<=l)continue;
    g.save();g.transform(u[0],u[1],v[0],v[1],o[0],o[1]);
    g.drawImage(tex.image,(l-x)*tex.scale,0,(r-l)*tex.scale,tex.image.height,l-x0,y,r-l,h);
    g.restore()
  }
}
function wingOutline(W){
  const p=new Path2D(),pts=outline[W.id].pts;
  for(let j=0;j<pts.length;j++){
    const [X,Y]=W.point(...pts[j]);
    if(!j)p.moveTo(X,Y);else p.lineTo(X,Y);
  }
  p.closePath();return p
}
function flyingThreads(g,W,P,F,energy){
  const {id,s,point,V}=W;
  const a=point(id?304:466,id?339:-337);
  // Free fibre ends, with positions evaluated at a slightly delayed angle.
  for(let j=0;j<(id?6:4);j++){
    const z=j/(id?5:3),wave=sin(V.q-.73-z*.6);
    const b=point(id?276-z*33:437-z*45,id?265-z*45:-340+z*14);
    const c=point(id?292:464,id?326:-341);
    const d=[a[0]+s*(18+z*34+8*wave),a[1]+(id?25+21*z:-2-z*19)+wave*19];
    const e=[a[0]+s*((id?25:11)+(id?60:36)*z+14*cos(V.q-.83*z)),a[1]+(id?19+z*48:12-39*z)+27*wave];
    const fn=bez([c[0],c[1]],[a[0],a[1]],d,e);
    ribbon(g,fn,t=>1.5*(1-t)+.09,A(j%2?P.gold:P.light,.21+.56*energy),20);
    if(j%3===0)dots(g,...e,1.15,A(P.linen,.7))
  }
}
function renderWing(g,f,W,tex,mark,power,P,energy){
  const boundary=wingOutline(W);
  const {point,id,s,V}=W;
  // Fine shadow and the little porcelain rim sit behind each exposed wing.
  g.save();g.translate(1.45*s,3.4);stroke(g,boundary,P.ink,3.4);stroke(g,boundary,P.gold,.84);g.restore();
  mapWing(g,W,tex);
  f.target(boundary);
  f.signature(()=>{
    clip(g,boundary,()=>{
      g.globalAlpha*=power*energy;
      mapWing(g,W,mark);
    })
  });
  // A moving grazing reflection follows the material's illuminated side.
  clip(g,boundary,()=>{
    const [xx,yy]=point(67,0),[X,Y]=point(416,0);
    const dark=abs(sin(W.rows[9].a-s*V.yaw));
    g.fillStyle=grad(g,xx,yy,X,Y,A(P.ink,.2),A(P.blue,.034),A(P.ink,.15+.3*dark));
    g.fillRect(0,0,1200,1200);
    const spot=point(184+sin(V.q-.33)*142,id?170:-134);
    stain(g,spot[0],spot[1],82,314,s*.63,P.light,.125+.08*dark);
    const [ix,iy]=point(115,id?105:-115),[jx,jy]=point(216,id?35:-75);
    if(id){
      // The closer forewing intercepts a little light at the shoulder.
      const edge=grad(g,jx,jy,ix,iy,A(P.ink,.42),A(P.ink,.20),A(P.ink,0));
      g.fillStyle=edge;g.fillRect(0,0,1200,1200)
    }
    const [sx,sy]=point(315+102*sin(V.q+.21),id?127:-174);
    stain(g,sx,sy,25,238,s*.45,P.light,.16*pow(1-dark,.65))
  });
  for(const [u,v] of (id?[[226,165],[270,291]]:[[426,-293],[305,-220],[353,-130]])){
    const [x,y]=point(u,v);
    glint(g,x,y,13+10*energy,energy*pow(max(0,cos(V.q*.98+s*.6+v*.021)),17),-.21+s*.11)
  }
  flyingThreads(g,W,P,W.F,cos(W.rows[18].a)**2*energy)
}
function feelers(g,W,P,F,amount){
  const {V,point}=W;
  for(const s of [-1,1]){
    const a=point(8*s,-84),b=point(50*s,-165),
      c=point((88+14*sin(V.q-.87))*s,-237),
      d=point((122+16*sin(V.q-1.23))*s,-205+13*cos(V.q-.27*s));
    const fn=bez(a,b,c,d),form=t=>fn(t*amount);
    ribbon(g,form,t=>5.4-3.18*t,P.bone);
    ribbon(g,form,t=>2.3-1.13*t,P.light);
    const [x,y]=form(1),[X,Y]=form(.97);
    oval(g,x,y,11*amount,3.9*amount,P.bone,atan2(y-Y,x-X),P.linen,.91);
    dots(g,x,y,1.9*amount,P.gold);
    for(let i=0;i<3;i++){
      const start=point(8*s,-40+20*i),end=point((28+8*i)*s,47+i*28+7*sin(V.q-.48*i));
      const foot=bez(start,point((38+i*7)*s,-21+16*i),point(21*s,42+11*i),end);
      ribbon(g,t=>foot(t*amount),t=>3.7-2.4*t,P.bone,23);
      ribbon(g,t=>foot(t*amount),t=>1.42-.9*t,P.gold,23)
    }
  }
}
function drawBody(g,W,tex){
  const {axis:u,vertical:v,origin:o}=W.row(0);
  g.save();
  g.transform(u[0],u[1],v[0],v[1],o[0],o[1]);blit(g,tex);g.restore()
}
function paintAir(P){
  const bb=[-105,-170,1410,1550];
  return texture(bb,1,g=>{
    const [x,y,w,h]=bb,r=rand(137);
    g.fillStyle=grad(g,0,y,0,y+h,'#0C213E','#154461','#133451','#091B36','#071129');
    g.fillRect(x,y,w,h);
    stain(g,651,490,720,938,.32,'#50888A',.41);
    stain(g,309,193,175,885,.73,'#82AAAA',.14);
    stain(g,968,791,144,960,.72,'#0B2047',.36);
    for(let i=0;i<250;i++){
      const u=x+r()*w,v=y+r()*h;
      stain(g,u,v,6+r()*121,24+r()*346,.48+r()*.49,i%3?'#97C4B8':'#061E36',r()*.024)
    }
    // Continuous, quieter bundles of warp curve with the background field.
    for(let j=0;j<19;j++){
      const k=r(),top=-535+2180*k;
      const fn=bez([top,-184],[top+154+r()*262,198+r()*384],[top-1170,474+r()*788],[top-608,1496]);
      rails(g,fn,11+r()*29,1.68+r()*3,A(j%3?P.glaze:P.gold,.029+r()*.038),.4+r()*.58,21,j*133,124)
    }
    // Cloth grain, constructed before the camera moves.
    const img=g.getImageData(0,0,w,h);
    for(let k=0;k<img.data.length;k+=4){
      const m=(k/4)%w,n=Math.floor(k/(w*4));
      const a=(r()+r()-1)*9.2+1.05*sin(m*2.1)+1.3*sin(n*1.92)+.7*sin((m+n)*1.87);
      for(let c=0;c<3;c++)img.data[k+c]+=a;
    }
    g.putImageData(img,0,0);
    g.fillStyle=radial(g,609,547,893,[0,'#06152C00'],[.44,'#04102800'],[.82,'#01091E36'],[1,'#01091E9C']);
    g.fillRect(x,y,w,h)
  })
}
// A few deep folds of the same woven material occupy the edges of the scene.
// Their curves turn around the action, leaving the object in open negative space.
function weaveSpace(P){
  return texture([-130,-185,1460,1600],1,g=>{
    const rng=rand('distant blue weft');
    const fields=[
      [[-165,842],[245,392],[-230,74],[385,-231],[-35,964],[384,415],[-282,194],[618,-187],.23],
      [[919,-230],[145,184],[297,561],[-215,768],[498,-184],[108,134],[421,446],[-195,594],.13],
      [[1402,98],[1229,362],[1049,777],[1610,1183],[1440,67],[1349,391],[755,741],[1609,1248],.16],
      [[1429,182],[1094,874],[1528,927],[671,1437],[1412,24],[856,813],[1493,1083],[311,1488],.135],
      [[-310,610],[143,713],[-151,1292],[633,1568],[-316,535],[285,801],[-76,1113],[970,1467],.139],
      [[-142,1166],[426,937],[1078,1411],[1374,881],[-221,1342],[430,795],[879,1437],[1499,678],.08]
    ];
    fields.forEach((field,k)=>{
      const [a,b,c,d,h,i,j,l,str]=field;
      const u=bez(a,b,c,d),v=bez(h,i,j,l);
      for(let n=0;n<74;n++){
        const mix=(n+rng())/74,phase=rng()*TAU,drift=1.4+rng()*3.5;
        const fn=t=>xy(u(t),v(t),mix+.024*sin(phase+t*drift));
        const intensity=str*(.32+.68*rng())*(.43+.57*sin(PI*mix));
        follow(g,fn,A(n%12?P.glaze:P.gold,intensity),.48+.63*rng(),95);
        if(n%7===0){
          const pos=.12+.79*rng();
          const thin=t=>fn(pos-.07+.14*t);
          ribbon(g,thin,t=>1.28*sin(t*PI),A(P.linen,1.6*intensity),26);
          for(let h=0;h<8;h++){
            const p=thin(rng());
            dots(g,...p,.55+1.36*rng(),A(P.gold,2*intensity))
          }
        }
      }
    });
  })
}
function air(g,P,F,set){
  const shiftX=16*sin(.017*F),shiftY=-64*ss(8,67,F)+156*ss(79,234,F);
  at(g,shiftX,shiftY,0,1,1,()=>blit(g,set.air));
  const ready=ss(96,182,F);
  // Parallax is slower in the distant fabric than in the fine fibres.
  at(g,-19*sin(F*.019),shiftY*1.12-31,0,1,1,()=>blit(g,set.weft));
  const xray=439+77*sin(.019*F);
  stain(g,xray,-74,394,882,.57,'#AFCDBF',.073);
  stain(g,xray+54,-204,93,941,.56,'#D8D6AE',.05);
  stain(g,944,185+shiftY*.54,185,700,.53,'#306778',.17);
  stain(g,602,597-69*ready,553+60*sin(F*.036),550,.16,'#89B5AC',.074+.108*ready);
  const lifted=ss(71,124,F)*ss(177,139,F);
  if(lifted>0){
    stain(g,588,532,497,477,-.16,'#8CBFB9',.16*lifted);
    stain(g,604,539,287,470,.29,P.gold,.102*lifted)
  }
  if(F>146){
    const {x,y,q}=butterfly(F),light=ss(148,192,F)*(.12+.056*cos(q-.84));
    stain(g,x,y,581,332,-.31,'#6EAFB2',light);
    stain(g,x,y-36,209,337,-.24,P.gold,.40*light)
  }
  // A handful of deep, de-focused flecks sit on other planes of the cloth.
  const r=rand(508);
  for(let i=0;i<178;i++){
    const z=.18+r()*.93,u=r()*1450-100,v=r()*1400-78,a=r()*TAU;
    const x=u+18*z*sin(F*.022+a)+z*shiftX;
    const y=(v+135+z*(shiftY-.4*F)+1400)%1400-100;
    const opacity=(.093+.33*z)*(.63+.37*sin(a+.045*F)),size=.76+r()**5*3.54;
    if(i%7===0){
      stain(g,x,y,6+size*5,6+size*5,0,i%3?P.linen:P.glaze,opacity*.27)
    }else if(i%11===0)glint(g,x,y,9*z,opacity*.79,-.3);
    else oval(g,x,y,size*z,size*.61*z,i%2?A(P.linen,opacity):A(P.glaze,opacity),a)
  }
}
function ripple(g,P,x,y,r,k){
  if(r<=0||k<=0)return;
  const seed=rand(4144);
  for(let j=0;j<11;j++){
    const h=r*(.122+j*.0004),dr=seed()*31;
    const a=TAU*seed(),tail=seed()+.34;
    const fn=t=>{
      const z=a+tail*t;
      return [x+(r+dr)*cos(z),y+(h+dr*.115)*sin(z)]
    };
    ribbon(g,fn,t=>(.77+1.3*seed())*sin(PI*t),A(j%3?P.glaze:P.gold,k*(.27+.52*seed())),32)
  }
}
function water(g,P,F,set,frags){
  if(F>169)return;
  const t=max(0,F-impact),rise=ss(85,165,F)*308,y=floor+rise;
  const D=cupPose(min(60,F)),x=contact.heel[0],pressure=exp(-D.gap/121);
  g.fillStyle=grad(g,0,y-183,0,y+219,A(P.bone,0),'#12314D','#21465B','#0D213A','#081B32');
  g.fillRect(0,y-183,1200,444);
  stain(g,574,y+20,651,155,0,'#5B8E95',.23);
  stain(g,618,y+11,363,47,-.018,P.glaze,.16);
  const pulse=ss(39,60,F)*(1-ss(65,96,F));
  for(const side of [-1,1])for(let j=0;j<21;j++){
    const dy=j*3.8+4*sin(.046*F+.26*j);
    const a=[590+side*820,y+17+dy],b=[597+side*483,y-102+dy],c=[588+side*455,y+104+dy],d=[590-side*67,y+39+dy];
    const fn=bez(a,b,c,d);
    ribbon(g,fn,t=>1.39*pow(sin(t*PI),1.46),A(j%5?P.glaze:P.gold,(.046+.125*pulse)*(.64+.36*sin(.7*j+F*.045))),42)
  }
  const randw=rand(46);
  for(let j=0;j<313;j++){
    const dist=(randw()+randw()-1)*188,u=randw()*1220-50+sin(.032*F+j*88)*7,v=y+dist+50;
    line(g,u,v,u+randw()**3*160,v,A(j%2?P.glaze:P.ink,(1-abs(dist/188))*(.04+.15*randw())),.47+randw())
  }
  if(F<71){
    const a=(1-ss(63,71,F))*(.50+.50*pressure);
    stain(g,D.x+35,y+4,285-111*pressure,34-18*pressure,0,P.ink,.82*a);
    stain(g,x,y,119-50*pressure,12-6*pressure,0,'#020D1D',a*pressure);
    // The reflected cup is painted in receding, wave-displaced horizontal strips.
    for(let j=0;j<65;j++){
      const yy=4*j;
      g.save();g.beginPath();g.rect(0,y+yy,1200,4);g.clip();
      g.globalAlpha=(.095+.14*pressure)*a*exp(-yy/130);
      g.translate(4*sin(j*3.7+F*.08)+2*cos(j*.5),2*y);
      g.scale(1,-1);
      at(g,D.x,D.y,D.tilt,D.scale,D.scale,()=>blit(g,set.cup));
      g.restore()
    }
  }
  if(t>0){
    stain(g,x,y,243,55,0,P.gold,.35*exp(-t/13));
    for(let k=0;k<3;k++){
      const u=t-4*k,r=782*(1-exp(-max(0,u)*.025));
      ripple(g,P,x,y,r,.93*exp(-.018*t));
    }
    if(frags)for(const q of frags){
      const height=max(0,y-q.y);
      stain(g,q.x,y+height*.18,sqrt(q.h.a.mass)*.82,5+height*.016,0,P.ink,.32*exp(-height/192));
      if(height<194)stain(g,q.x,2*y-q.y,34,29,0,P.linen,.23*exp(-height/94))
    }
  }
}


// Cup-first impact. A stress front uncovers the same shared fracture graph
// later used by the moving porcelain. The handle is cut out before any marks.
function cracks(set,P){
  return texture(CUP,2,g=>{
    blit(g,set.cup);g.globalCompositeOperation='source-in';
    g.fillStyle=P.ink;g.fillRect(...CUP);
    const layer=texture(CUP,2,h=>{
      for(const z of set.links)stroke(h,z.a.path,P.bone,2.2);
      h.translate(-1.1,-1.1);
      for(const z of set.links)stroke(h,z.a.path,P.gold,1);
    });
    g.globalCompositeOperation='destination-in';blit(g,layer)
  })
}
function cupScene(g,f,F,set,P){
  const D=cupPose(min(F,60));
  at(g,D.x,D.y,D.tilt,D.scale,D.scale,()=>{
    blit(g,set.cup);
    clip(g,path(BODY),()=>{
    const c=-190+164*ss(0,60,F);
      stain(g,c,5,47,144,-.26,P.light,.23);
      stain(g,c-32,-13,9,104,-.18,P.light,.31);
      const brush=bez([c-60,-113],[c-34,-118],[c-9,68],[c+38,109]);
      ribbon(g,brush,t=>11*sin(PI*t)**.84,A(P.light,.33),24);
      rails(g,brush,4,4.6,A(P.light,.33),.82,.2,442);
      stain(g,217-88*ss(0,60,F),7,27,148,.36,P.blue,.14)
    });
    f.signature(()=>{
      clip(g,path(BODY),()=>{
        for(const offset of [0,1]){
          const t=u=>[-276*cos(u*PI),-151+68*sin(u*PI)+26+offset*12];
          rails(g,t,4,2.2,A(P.linen,.66),.71,.65,offset,107)
        }
      })
    });
    const edge=.16+.39*ss(-5,49,F);
    const x=-284*cos(edge*PI),y=-151+67*sin(edge*PI);
    glint(g,x,y,16+.9*F,.77-.5*ss(28,58,F),-.15);
    glint(g,371,-117,19,.63*ss(4,27,F),.18);
    if(F>=60){
      const front=new Path2D();
      front.arc(...heel,max(1,(F-59.55)*163),0,TAU);
      clip(g,front,()=>blit(g,set.cracks))
    }
  })
}
function impactDebris(g,P,F,front){
  const t=F-60;
  if(t<0||t>112)return;
  const [x0,y0]=contact.heel,gen=rand('biscuit');
  if(front&&t<16){
    const flare=exp(-t*.227);
    stain(g,x0,y0,258+t*12,37,0,P.gold,.40*flare);
    stain(g,x0,y0,121+t*7,104,0,P.light,.59*flare);
    stain(g,x0,y0,336+t*8,5,0,P.light,.94*flare);
    stain(g,x0,y0,34,8,0,P.light,.97*flare);
    const sparks=rand('radial');
    for(let j=0;j<32;j++){
      const a=-PI*sparks(),v=6+sparks()*14;
      const len=v*(t+1.3),dx=cos(a),dy=sin(a);
      line(g,x0+dx*(len-v),y0+dy*(len-v),x0+dx*len,y0+dy*len,A(P.light,flare*.76),.68+sparks()*.82)
    }
  }
  for(let i=0;i<287;i++){
    const angle=-.12-gen()*(PI-.24),distance=gen()**.7,velocity=5+distance*21,z=gen(),life=22+68*gen(),drift=gen()*TAU,L=1+5*gen()**3;
    if((z>.67)!==front||t>life)continue;
    const v=velocity*cos(angle),w=velocity*sin(angle),a=.13+.25*z;
    const u=t+1.2,hit=-2*w/a;
    const bounce=max(0,u-hit),xx=x0+v*(u-.59*bounce)*.76+sin(drift+.11*t)*.2*t,
        yy=y0+z*11+(bounce?.36*w*bounce+.5*a*bounce*bounce:w*u+.5*a*u*u);
    if(yy>floor+z*14)continue;
    const alpha=ss(life,life*.46,t)*(.34+z*.63),spin=drift+t*(z-.5)*.5;
    if(i%13===0){
      const ax=xx-v*.18,ay=yy-(w+a*u)*.18;
      line(g,ax,ay,xx,yy,A(P.gold,alpha),1.6*z+.35);
      glint(g,xx,yy,L*3.3,alpha,spin)
    }else at(g,xx,yy,spin,L,L,()=>poly(g,[[0,-.78],[-1,.32],[.94,.48],[.42,-.22]],A(i%3?P.linen:P.gold,alpha)))
  }
}
function currents(g,P,F,links){
  if(F<64||F>187)return;
  const r=rand('lines traced by airborne gold');
  // The long strands are time samples of actual chips, ending at their edges.
  const R=[];
  for(let j=0;j<=10;j++)R.push(rig(F-1.52*j));
  for(const h of links){
    const q=r(),d=r();
    if(h.i%4===2)continue;
    const k=ss(h.start,h.start+14,F)*ss(h.end+11,h.end-9,F);
    if(k<.002)continue;
    const nodes=R.map((a,j)=>poseShard(h,F-j*1.52,a));
    const fn=t=>{
      const u=10*sat(t),j=min(9,Math.floor(u));
      const a=nodes[j],b=nodes[j+1];
      return [lerp(a.x,b.x,u-j),lerp(a.y,b.y,u-j)]
    };
    for(let j=0;j<2+(h.i%4===0?3:0);j++){
      const trace=t=>{
        const [x,y]=fn(t);
        return [x+j*2.72*sin(4*t+h.phase),y+j*3.14*cos(t*5+h.phase)]
      };
      ribbon(g,trace,t=>(1.4+.52*q)*(1-t),A(j?P.linen:P.gold,(j?.36:.66)*k),21)
    }
    const [x,y]=fn(d*.91);
    dots(g,x,y,1.93,A(P.light,.74*k))
  }
}
function looseDust(g,P,F,front){
  if(F<85)return;
  const randm=rand('under the wings');
  for(let j=0;j<248;j++){
    const start=97+randm()*180,s=randm()>.5?1:-1,k=.27+.78*randm(),life=28+randm()*59,a=randm()*TAU,depth=randm(),size=.35+randm()**2*2.6;
    const t=(F-start)/life;
    if(t<0||t>1||front!==(depth>.72))continue;
    const V=butterfly(start),x=V.x+V.scale*s*(182+236*k+110*t)+sin(a+t*5)*19,y=V.y+V.scale*(75+110*cos(a))+(89+156*k)*t+119*t*t;
    const fade=pow(sin(t*PI),1.15)*depth;
    if(j%11===0)glint(g,x,y,11.5,fade,-.12);
    else oval(g,x,y,size*.75,size*1.61,A(j%2?P.linen:P.gold,.81*fade),a+t*5)
  }
}
function init(P){
  const air=paintAir(P),weft=weaveSpace(P),cup=cupArt(P),wings=[wing(P,0,false),wing(P,1,false)],marks=[wing(P,0,true),wing(P,1,true)],body=trunk(P);
  const links=fracture(P,cup,wings,body),set={cup,wings,marks,body,links,air,weft};
  set.cracks=cracks(set,P);
  return set
}
function chipsAt(F,R,atlas){
  return atlas.links.map(k=>poseShard(k,F,R)).sort((a,b)=>a.z-b.z)
}
function subject(g,f,atlas,F,R,power,pieces){
  const P=f.P;
  if(F<63)cupScene(g,f,F,atlas,P);
  else{
    const trunkW=R.panels['2/1'];
    if(F>=143)feelers(g,trunkW,P,F,ss(143,176,F));
    if(pieces){
      for(const q of pieces)drawChip(g,q,P,F)
    }
    // After docking the cut surfaces lie flush; the whole weave becomes visible.
    if(F>=176){
      const joined=ss(175,179,F);
      g.save();g.globalAlpha*=joined;
      for(const s of R.V.yaw>0?[1,-1]:[-1,1]){
        for(const id of [1,0]){
          const W=R.panels[id+'/'+s];
          renderWing(g,f,W,atlas.wings[id],atlas.marks[id],power,P,ss(175,191,F))
        }
      }
      drawBody(g,trunkW,atlas.body);g.restore()
    }
  }
}
// A short virtual exposure smooths just the fast sections. All subposes are
// recomputed from the same equations, so seeking works in either direction.
function exposure(g,f,atlas,F,R,power,pieces){
  let span=0,count=1;
  if(F>36&&F<60){
    const speed=abs(cupPose(F+.5).y-cupPose(F-.5).y);
    count=speed>19?5:3;span=.164
  }else if(F>=64&&F<165){
    count=F<96?5:3;span=F<97?.166:.125
  }else if(F>=179&&F<299){
    const L=rig(F-.5),H=rig(F+.5);
    let speed=0;
    for(const s of [-1,1])for(const i of [0,1]){
      const uv=i?[307,342]:[467,-341],k=i+'/'+s;
      const a=L.panels[k].point(...uv),b=H.panels[k].point(...uv);
      speed=max(speed,hypot(a[0]-b[0],a[1]-b[1]))
    }
    count=speed>55?7:speed>30?5:speed>17?3:1;
    span=min(.156,9.6/max(1,speed))
  }
  if(count===1){subject(g,f,atlas,F,R,power,pieces);return}
  const scratch=surface(1200,1200,()=>{}),ctx=scratch.getContext('2d');
  const weights=count===3?[59,137,59]:count===5?[31,50,93,50,31]:[17,27,46,75,46,27,17];
  const composed=surface(1200,1200,h=>{
    h.globalCompositeOperation='lighter';
    for(let i=0;i<count;i++){
      const off=(i/(count-1)-.5)*span,t=F+off;
      const pose=off===0?R:rig(t);
      const chips=off&&pieces?chipsAt(t,pose,atlas):pieces;
      ctx.clearRect(0,0,1200,1200);
      subject(ctx,f,atlas,t,pose,power,chips);
      h.globalAlpha=weights[i]/255;
      h.drawImage(scratch,0,0)
    }
  });
  g.drawImage(composed,0,0)
}
function draw(g,f){
  const F=f.frame,P=f.P,atlas=f.memo('kiln-19',()=>init(P)),R=rig(F);
  const power=f.bind(R.span*ss(175,179,F));
  const time=max(0,F-60),pieces=F>=63&&F<=178?chipsAt(F,R,atlas):null;
  g.save();
  air(g,P,F,atlas);
  const impulse=exp(-time*.178);
  g.translate(4.7*impulse*sin(time*1.545),8.4*impulse*sin(time*1.73));
  water(g,P,F,atlas,pieces);
  impactDebris(g,P,F,false);
  looseDust(g,P,F,false);
  if(F>=63&&F<=187)currents(g,P,F,atlas.links);
  exposure(g,f,atlas,F,R,power,pieces);
  impactDebris(g,P,F,true);
  looseDust(g,P,F,true);
  g.restore()
}
return {draw}
})();
function draw(g,f){Loom.draw(g,f)}

