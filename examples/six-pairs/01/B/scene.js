// 潮生 / B1. The whole scene is analytic in time. Only undisturbed materials are memoized.
const Tide = (()=>{
  const {clamp:k,mix:L,ease:E,rand:toss,tint,alpha:A,ribbon,gradient:grad,oval,stain,poly,clip,paint,line,surface,local} = C;
  const {cos,sin,abs,min,max,sqrt,pow,exp,atan2,hypot,floor,PI} = Math;
  const TAU=2*PI, H=776, SEA=906, APEX=3.84, PEAK=395;
  const sq=x=>x*x, G=x=>exp(-x*x);
  const table=(()=>{let r=toss(1374),b=new Float32Array(256*256);for(let i=0;i<b.length;i++)b[i]=r()*2-1;return b})();
  function noise(x,y){
    let X=floor(x),Y=floor(y),u=x-X,v=y-Y;
    X&=255; Y=(Y&255)<<8; const X1=(X+1)&255,Y1=(Y+256)&65535;
    u=u*u*(3-2*u);v=v*v*(3-2*v);
    return L(L(table[Y+X],table[Y+X1],u),L(table[Y1+X],table[Y1+X1],u),v)
  }
  function fb(x,y,n){
    let a=.56,s=0;
    for(let j=0;j<n;j++){s+=a*noise(x,y);let b=1.65*x+1.25*y+6;y=-1.25*x+1.65*y+3;x=b;a*=.575}
    return s
  }
  function image(w,h,make){
    return surface(w,h,g=>{
      const im=g.createImageData(w,h),d=im.data;let i=0;
      for(let y=0;y<h;y++)for(let x=0;x<w;x++,i+=4)make(d,i,x,y);
      g.putImageData(im,0,0)
    })
  }
  function wool(g,points,color,width=1){
    if(points.length<2||width<=0)return;
    g.beginPath();g.moveTo(...points[0]);
    for(let i=1;i<points.length;i++)g.lineTo(...points[i]);
    g.strokeStyle=color;g.lineWidth=width;g.stroke()
  }
  function sample(n,fn,lo=0,hi=1){let pts=[];for(let i=0;i<=n;i++)pts.push(fn(L(lo,hi,i/n),i));return pts}
  function path(points){
    let p=new Path2D();p.moveTo(...points[0]);for(let i=1;i<points.length;i++)p.lineTo(...points[i]);p.closePath();return p
  }
  function comet(g,x,y,X,Y,w,c,bend=0){
    let dx=X-x,dy=Y-y,n=hypot(dx,dy);if(n<.01)return;
    let u=dy/n,v=-dx/n,bx=x+dx*.42+u*bend,by=y+dy*.42+v*bend;
    g.beginPath();g.moveTo(x,y);
    g.quadraticCurveTo(bx+w*u,by+w*v,X,Y);g.quadraticCurveTo(bx-w*u,by-w*v,x,y);g.fillStyle=c;g.fill()
  }
  function light(g,x,y,rx,ry,c,alpha,fall=.18){
    if(alpha<.001||rx<.01||ry<.01)return;
    g.save();g.translate(x,y);g.scale(rx,ry);
    let p=g.createRadialGradient(0,0,0,0,0,1);
    p.addColorStop(0,A(c,alpha));p.addColorStop(.28,A(c,alpha*fall*2.0));p.addColorStop(.61,A(c,alpha*fall*.56));p.addColorStop(1,A(c,0));
    g.fillStyle=p;g.fillRect(-1,-1,2,2);g.restore()
  }
  function jewel(g,x,y,r,c,a=1){
    if(a<=.001||r<.05)return;
    g.save();g.globalAlpha*=k(a);
    light(g,x,y,r*9,r*9,c,.39);
    oval(g,x,y,r,r,c);
    if(r>.9){
      comet(g,x,y-r*5.6,x,y+r*5.6,r*.68,c);
      comet(g,x-r*3.8,y,x+r*3.8,y,r*.64,c);
      oval(g,x,y,r*.55,r*.55,'#fff')
    }
    g.restore()
  }
  function lens(t){
    const rise=E(.65,3.85,t),catchup=E(3.65,6.15,t),tilt=E(5.34,8.74,t);
    const cx=481+122*rise+104*catchup-53*tilt;
    const s=1.138-.146*rise+.041*catchup-.063*tilt;
    const y=817+124*rise-66*catchup+162*tilt+6*E(8.74,10.7,t);
    return {cx,s,y}
  }
  function skyPaper(){
    let rnd=toss(501);
    return image(1720,1152,(d,i,u,v)=>{
      const x=u-240,y=v-346;
      let h=k((y+136)/925),dh=k(1-h);
      let hill=G((x-467)/670);
      let cloud=fb(x*.0027+3.3,y*.0052,5), thin=fb(x*.009+1.65*cloud,y*.026+cloud*1.7,4);
      let gas=.52*cloud+.45*thin+.05*noise(x*.09,y*.12);
      let coast=G((y-698+39*cloud)/110);
      let c=G((y-585+.26*x-120*cloud)/130)*.26+coast*.76+.04;
      let veils=(G((y-471+65*sin(.004*x)+44*thin)/78)*.8+G((y-635+35*thin)/62))*(1.1-hill*.9);
      let pen=fb(x*.014+cloud,y*.123+.015*x,3)*.15;
      let lum=G((H-y)/250)*hill*(.77+gas*.45+pen*.13)+.272*G((y-670)/500)*hill;
      let mist=(gas+.2+pen)*c+veils*(gas+.12+pen*.4);
      let grit=(rnd()+rnd()-1)*4;
      d[i]=3+h*h*6+lum*66+mist*23+grit;
      d[i+1]=12+h*18+h*h*10+lum*116+mist*38+grit;
      d[i+2]=26+19*h+lum*106+mist*40+grit;
      d[i+3]=255
    })
  }
  function sky(g,f,t,b){
    const P=f.P;
    // The higher sky pans less than the near waves.
    g.save();g.translate((b.cx-607)*.32,0);
    g.drawImage(f.memo('cold press',skyPaper),-240,-346);
    const r=toss(3470);
    for(let i=0;i<2060;i++){
      let x=r()*1620-183,y=r()*1070-312,phase=r()*12,mag=r()**5;
      const energy=E(754,250,y)*( .56+.44*mag)*(.79+.21*sin(2.8*t+phase));
      let size=.31+1.08*mag;
      if(i%109===0)jewel(g,x,y,1.3+mag*.91,i%2?P.star:P.spray,energy);
      else{g.fillStyle=A(i%5?P.spray:P.star,energy);g.fillRect(x,y,size,size)}
    }
    // A narrow, cold crescent above the departing swell.
    const mx=130,my=276;
    g.save();g.globalCompositeOperation='lighter';
    light(g,mx,my,222,222,'#78CCBA',.33,.27);
    light(g,mx,my,69,69,P.mist,.27);g.restore();
    local(g,mx,my,.29,1,1,()=>{
      const moon=new Path2D();
      moon.arc(0,0,34,-1.18,2.59,false);
      moon.bezierCurveTo(.4,29,30,-3,34*cos(-1.18),34*sin(-1.18));
      moon.closePath();
      paint(g,moon,grad(g,0,-23,-6,31,P.celadon,P.star));
    });
    g.restore()
  }
  // Each depth is a free band of water. Its ridges transport the broken reflections.
  function oceanRows(){
    const r=toss('swells');
    return Array.from({length:30},(_,i)=>{
      let z=i/29,dy=8+605*pow(z,2.17),h=(1.3+30*z*z)*(.56+r()*.81);
      let phase=r()*9;
      return {i,z,ym:H+dy,h,phase,w:(38+372*z*z)*(.75+r()*.54),pace:.74+r()*.52}
    })
  }
  function swell(row,x,t){
    const {h,phase,w,pace,z}=row;
    const t0=t*pace,u=x/w+phase+.062*sin(x/w*4+t0);
    const asym=.34*sin(3.15*u+t0*.8+phase);
    let a=.77*sin(u*3.13+t0+asym)+.42*cos(u*5.33-t0*1.36+phase)+.21*sin(11.36*u+t0*2.13);
    const small=.086*sin(15.5*u+t0*3.9)+.051*sin(31*u-t0*5.3)+.03*sin(48*u+3.17*t0);
    let y=row.ym-h*((a+.24*a*a+small)*(.89+.38*cos(1.31*u-t0*.94))+sin(1.07*u+t0*.74));
    // The leading pressure pulse and the two rings expand independently.
    let d=abs(x-370)-136*(t-1.46),dd=abs(x-887)-187*(t-5.48);
    y-=G((row.ym-SEA)/81)*(
      28*G((t-1.36)/.69)*G((x-382)/123)+
      24*G((t-1.86)/1.32)*G(d/79)*cos(d*.03)+
      31*G((t-5.95)/1.42)*G(dd/92)*cos(dd*.028)
    );
    // Keep projected waterline coordinates on the same subpixel grid across JS tiers.
    return Math.round(y*256)/256
  }
  function waves(g,f,t,near){
    let rows=f.memo('rows',oceanRows),P=f.P;
    let night=E(5,8.1,t),rise=G((t-1.91)/1.08),strike=G((t-5.71)/.93);
    if(!near){
      g.fillStyle=grad(g,0,H,0,980,'#6B9394','#316469','#0C3341','#0C252C');
      g.fillRect(-250,H,1800,800);
      light(g,454,H,536,33,P.spray,.33);
    }
    for(let row of rows){
      let {z,h,ym,i,phase,w}=row;if(near!==(ym>SEA-6))continue;
      let far=E(0,.33,z),depth=E(.14,.98,z),tinting=.53+.43*cos(phase);
      let sea=tint(tint('#699493','#114D51',far),P.deep,depth);
      let dark=tint(tint('#2F5B63','#082E36',far),P.night,depth);
      let crest=tint(tint(P.mist,P.jade,far),'#163F4A',depth*.78);
      crest=tint(crest,P.night,.06+.19*tinting);
      sea=tint(sea,P.night,.08+.22*tinting);
      let top=sample(floor(1670/(1.6+z*3.2)),x=>[x,swell(row,x,t)],-215,1455);
      let shape=path([...top,[1455,1560],[-215,1560]]);
      paint(g,shape,grad(g,0,ym-h,0,ym+h*2.45,[0,crest],[.27,sea],[.72,dark],[1,P.night]));
      clip(g,shape,()=>{
        let r=toss(5036+i),n=floor(135-54*z);
        for(let j=0;j<n;j++){
          let x0=r()*1710-240, offset=r()**1.68,sp=(1-offset)*.96+.18;
          let wide=1.3+(1+z*2)*r()*.36, D=(.1+r()**2)*w*.79;
          let x=x0-20*z*sin(1.38*t+phase+offset*4);
          let a=(.044+r()*.24)*sp;
          let col=r()<.64?P.mist:dark;
          let points=sample(7,v=>{
            let u=x+v*D;return [u,swell(row,u,t)+h*(.056+offset*2.15+v*.49*sin(x0))]
          });
          wool(g,points,A(col,a),(.21+z*z*2.72)*wide)
        }
      });
      // Silver, short and flat in the distance. Near us it breaks into long tufts.
      let r=toss('ripples '+i),N=192-97*z;
      for(let j=0;j<N;j++){
        let x0=r()*1640-215,phase2=r()*7,rr=r(),width=r(),d=r()**2;
        let x=x0+z*15*cos(1.35*t+phase2),y=swell(row,x,t);
        let a=G((x-166)/113)*.81+G((x-635)/(121+114*z))*night*.93+
          G((x-387)/169)*rise*.9+G((x-878)/193)*strike;
        let facing=k((ym-y)/h*.57+.33);
        let shine=(.18+.8*G((sin(t*1.94+phase2+.009*x)-.31)*2.9))*(.08+.44*facing+.96*a);
        if(shine<.043)continue;
        let D=(.04+.52*rr*rr)*w*.51+1,broad=.64+width*(.7+2.77*z);
        let Y=d*h*.51;
        let p=sample(6,v=>[x+v*D,swell(row,x+v*D,t)+Y+.8*v]);
        wool(g,p,A(a+.34*facing>.62?P.star:P.celadon,shine*.88),broad);
        if(shine>.87&&rr>.44)jewel(g,x,y+Y,.48+1.6*width*width,P.star,(shine-.82)*2)
      }
      // Broken reflection crosses the swell instead of tracing it.
      let rip=toss(i+22);
      for(let j=0;j<157;j++){
        const x=rip()*1640-215,y0=rip()**1.55;
        let y=swell(row,x,t)+y0*(3.7+z*51);
        const r0=rip(),rr=rip(),phase3=rip()*8;
        let l=G((x-184)/111)*.71+G((x-637)/193)*night*.86+
          G((x-389)/130)*rise*.87+G((x-891)/200)*strike;
        let a=k(.082+.18*r0+.82*l)*(.17+.82*G(1.9*cos(t*2.18+phase3)));
        let D=(1.4+rr**2*32)*(.23+z*1.62);
        if(a>.064){
          comet(g,x-D*.6,y,x+D*.4,y-.4+r0*2,.39+z*(.85+r0*3.6),A(l>.4?P.star:P.celadon,a),rr*2-.5);
          if(a>.43&&rr>.48){
            comet(g,x-D*.66,y+3,x+D*.18,y+2.5,.44+z,A(P.spray,a*.84),-1.2);
            if(a>.65&&r0>.63)jewel(g,x+1,y+.4,1.35*rr+.55,P.spray,a)
          }
        }
      }
    }
  }

  // The whale. x is muscle-chain arclength, y is transverse distance in that section.
  // The mandible is heavy toward the front. Keep the caudal peduncle narrow.
  const girth=[
    [-432,-1,1],[-422,-13,12],[-397,-18,16],[-352,-23,22],[-308,-36,31],[-276,-44,40],
    [-239,-53,51],[-210,-62,60],[-168,-72,72],[-133,-83,84],[-77,-98,98],
    [-7,-110,112],[60,-115,122],[124,-116,124],[166,-114,120],[205,-107,112],
    [237,-95,105],[255,-90,101],[295,-80,91],[336,-66,75],[363,-53,61],
    [380,-36,47],[389,-23,30],[393,-11,16],[394,0,3],[395,2,2]
  ];
  function section(x,j){
    let b=1;while(b<girth.length-1&&girth[b][0]<x)b++;
    let a=b-1,p=girth[a],q=girth[b],lo=girth[max(0,a-1)],hi=girth[min(girth.length-1,b+1)];
    let h=q[0]-p[0],u=k((x-p[0])/h),v=1-u;
    return p[j]*v*v*(1+2*u)+q[j]*u*u*(1+2*v)+
      h*(u*v*v*(q[j]-lo[j])/(q[0]-lo[0])-u*u*v*(hi[j]-p[j])/(hi[0]-p[0]))
  }
  const shapeTable=Array.from({length:831},(_,i)=>[section(i-434,1),section(i-434,2)]);
  function shell(x,q){
    let j=k(x+434,0,829.999),i=floor(j),r=j-i,side=q<0?0:1;
    return L(shapeTable[i][side],shapeTable[i+1][side],r)*abs(q)
  }
  function rig(t){
    const dt=t-APEX,x=583+dt*109,y=PEAK+125*dt*dt;
    const a=1.59*Math.tanh(dt*.481)-.156;
    // A wave travels down the spine. The exhausted tail first folds then whips clear.
    const angle=u=>a+(.116+.085*sin(dt*1.6))*E(72,304,u)
      +(-.88*G((dt+.14)/1.28)+.46*G((dt-1.89)/.96)+.34*G((dt+2.3)/.51))*E(19,394,-u)
      +.135*E(245,426,-u)*sin(dt*4.32+.005*u);
    let points=new Array(221);
    points[110]={x,y,c:cos(a),s:sin(a),a};
    for(let d of [-1,1]){
      let bx=x,by=y;
      for(let i=d;abs(i)<=110;i+=d){
        let u=i*4,m=angle(u-2*d),aa=angle(u);bx+=4*d*cos(m);by+=4*d*sin(m);
        points[i+110]={x:bx,y:by,c:cos(aa),s:sin(aa),a:aa}
      }
    }
    function pos(u,v=0){
      let z=k(u/4+110,0,219.999),i=floor(z),w=z-i,p=points[i],q=points[i+1];
      return [L(p.x-v*p.s,q.x-v*q.s,w),L(p.y+v*p.c,q.y+v*q.c,w)]
    }
    function skin(u,q){return pos(u,shell(u,q))}
    const top=sample(287,u=>skin(u,-1),-432,394),belly=sample(287,u=>skin(u,1),394,-432);
    const fluke=pos(-402),tailA=angle(-402)+.22*sin(dt*3.54+.65)-.10;
    const beat=sin(2.56*dt-.71),roll=sin(dt*1.57-1.5);
    const span=.84+.14*cos(dt*2.65-1.2);
    let tip=(d)=>[
      fluke[0]+cos(tailA)*(-111+d*11)-sin(tailA)*d*span*171,
      fluke[1]+sin(tailA)*(-111+d*11)+cos(tailA)*d*span*171
    ];
    return {x,y,a,dt,pos,skin,top,belly,shape:path(top.concat(belly)),tailA,fluke,angle,span,tip,beat,roll}
  }
  function tail(g,f,w){
    const P=f.P,t=f.t;
    local(g,...w.fluke,w.tailA,1,w.span,()=>{
      for(let side of [-1,1]){
        local(g,0,0,0,1,side,()=>{
          const xx=-111+11*side;
          let mark=new Path2D();
          mark.moveTo(21,-4);mark.lineTo(19,21);
          mark.bezierCurveTo(10,43,8,70,-13,98);
          mark.bezierCurveTo(-36,129,-76,152,xx,171);
          mark.bezierCurveTo(xx+14,150,-69,113,-77,80);
          mark.quadraticCurveTo(-78,62,-81,57);mark.lineTo(-78,50);
          mark.quadraticCurveTo(-77,30,-69,16);mark.quadraticCurveTo(-63,7,-49,0);
          mark.lineTo(5,-4);mark.closePath();
          const dark=side<0;
          paint(g,mark,grad(g,5,17,-92,122,[0,P.deep],[.38,dark?'#102D3C':'#0E4749'],[.75,dark?'#143C4B':P.jade],[1,P.mist]));
          clip(g,mark,()=>{
            let r=toss(382+side);
            for(let i=0;i<93;i++){
              const y=r()*158,x0=12-.24*y-.00245*y*y+r()*42;
              let D=53+r()*76;
              comet(g,x0,y,x0-D,y+9+29*r(),.6+8*r(),A(i%4===0?P.celadon:P.night,.12+r()*.35),-4-11*r())
            }
            for(let i=0;i<329;i++){
              let y=r()*178,x=-94+r()*39+15*sin(y*.042);
              oval(g,x,y,1+r()**3*7,.4+r()*1.9,A(i%3?P.spray:P.deep,r()*.6),-.41)
            }
            paint(g,mark,null,A(P.spray,.51),4.6);
          });
          paint(g,mark,null,A(P.celadon,.67),1.4);
          wool(g,[[13,30],[-7,78],[-27,108],[-70,139],[xx,171]],A(P.star,.55),1.36);
          jewel(g,xx,171,2.31,P.star,.58+.4*sin(t*5+side))
        })
      }
      ribbon(g,v=>[37-92*v,2*sin(v*3.1)],v=>30*pow(1-v,.75),'#0F3940',20);
      comet(g,24,-13,-47,2,4.5,A(P.mist,.53),5)
    })
  }
  function dorsal(g,w,P){
    // Small falcate dorsal fin, with its leading edge embedded in the back.
    let d=new Path2D();
    d.moveTo(...w.pos(-120,-65));
    d.bezierCurveTo(...w.pos(-153,-67),...w.pos(-185,-116),...w.pos(-239,-104));
    d.bezierCurveTo(...w.pos(-202,-77),...w.pos(-253,-51),...w.pos(-303,-30));
    d.lineTo(...w.pos(-159,-32));d.closePath();
    paint(g,d,grad(g,...w.pos(-192,-111),...w.pos(-192,-50),P.celadon,P.pine,P.deep),P.celadon,1.8);
    clip(g,d,()=>{
      for(let j=0;j<9;j++){
        let [x,y]=w.pos(-230+5*j,-107),[X,Y]=w.pos(-208+9*j,-56);
        comet(g,x,y,X,Y,1+j%3,A(P.night,.33),9)
      }
    })
  }
  function fin(g,f,w,near){
    const P=f.P;
    // Skeletal attachment, independent sweep and foreshortening on the far flipper.
    let n=near?1:-1,base=w.pos(near?66:70,near?42:65),d=w.dt;
    let swim=E(-2.72,-.43,d)*(1-E(.43,2.6,d));
    let angle=w.angle(64)+(near?2.77-.42*swim+.18*w.beat:2.15-.96*swim+.23*cos(2.4*d));
    let ext=near?.87+.18*swim:.61+.14*swim;
    let width=near?.78+.23*swim:.68;
    local(g,...base,angle,ext,n*width,()=>{
      // Long rounded leading edge with tubercles, swept tip and shallow trailing scallops.
      let edge=v=>(-8-52*pow(max(0,sin(PI*pow(v,.74))),.72)-12*v+81*v*v*v
        +3.1*sin(19*PI*v+.74)*E(.03,.12,v)*E(.89,.64,v));
      let back=v=>(2+26*sin(PI*pow(v,.55))+65*v*v*v+15*(1-v)-6*v+1.8*sin(39*v+1)*sin(PI*v));
      let a=sample(132,v=>[v*326,edge(v)]),b=sample(82,v=>[v*326,back(v)],1,0);
      let shape=path(a.concat(b));

      paint(g,shape,grad(g,4,-15,317,37,
        [0,near?'#0B3236':P.deep],[.23,near?P.pine:'#2D5A60'],[.53,near?'#467E7C':'#548485'],
        [.76,near?'#779E99':'#688D91'],[1,P.spray]));
      clip(g,shape,()=>{
        let r=toss(near?465:945);
        const pt=(u,v)=>[326*u,L(edge(u),back(u),v)];
        let inner=sample(63,u=>pt(u,.10+.18*sin(5*u+.1)+.026*sin(36*u)+.031*cos(119*u)+.31*E(.48,.91,u)));
        poly(g,inner.concat(b),grad(g,16,-33,270,59,[0,P.deep],[.49,near?'#0E4249':'#234B56'],[.82,near?P.pine:'#426B76'],[1,P.mist]));
        for(let i=0;i<386;i++){
          let x=r()*.92,y=r(),amp=.06+.29*r(),off=r()*.21;
          let p=pt(x,y),q=pt(k(x+.028+off),k(y+.17*r()-.085));
          comet(g,...p,...q,.4+7*r()**3,A(i%3===0?P.night:P.celadon,amp),r()*6-3)
        }
        for(let i=0;i<425;i++){
          let u=r(),v=r()**2*.68;
          let x=pt(u,v);
          oval(g,...x,.4+4.4*r()**2,.34+2.9*r()**3,A(i%5===0?P.deep:P.spray,.22+r()*.6),-1+2*r())
        }
        wool(g,a,A(P.spray,.75),6.2);wool(g,b,A(P.night,.52),4.8);
      });
      wool(g,a,A(P.star,near?.77:.34),1.3);
      wool(g,b.slice(0,64),A(P.mist,.65),1.11);
      for(let i=0;i<8;i++){
        let v=(i+.52+.19*sin(i*14.8))/9;
        oval(g,326*v,edge(v)+.73,3.7-v*1.5,2.3-v,P.spray,.18)
      }
      if(near){
        // Blend the socket into the shoulder, keeping the caudal crease.
        stain(g,5,0,41,27,.1,P.deep,.69);
        comet(g,-12,-6,45,-50,3,A(P.mist,.72),6);
        comet(g,8,17,79,38,6,A(P.night,.7),5)
      }
    })
  }
  function glazing(g,w,P){
    const bands=[
      [-1,'#A2DCCD'],[-.944,'#448F88'],[-.81,'#1B6360'],[-.56,'#0B3B40'],
      [-.30,'#082938'],[-.06,'#061F2E'],[.23,'#0A3035'],[.53,'#185256'],
      [.76,'#497A7C'],[.92,'#9BBDB4'],[1,P.mist]
    ];
    let lo=sample(92,x=>w.skin(x,-1),-412,395);
    for(let i=1;i<bands.length;i++){
      const [a,ca]=bands[i-1],[b,cb]=bands[i];
      for(let j=1;j<=6;j++){
        let s=j/6,y=L(a,b,s);
        let hi=sample(92,x=>w.skin(x,y),-412,395);
        let col=tint(ca,cb,s);
        // Slightly overlapping bands keep pigment on the creases without pinholes.
        poly(g,lo.concat(hi.slice().reverse()),col,col,1.14);lo=hi
      }
    }
    let r=toss(564);
    for(let i=0;i<405;i++){
      let x=-425+790*r(),y=2*r()-1;
      let col=i%3===0?P.celadon:P.night;
      let len=9+116*r()**2,h=r()*.10;
      let a=w.skin(x,y),b=w.skin(min(393,x+len),y-h);
      comet(g,...a,...b,1+r()**2*14,A(col,.06+r()*.23),r()*7-2)
    }
  }
  function rake(g,f,w,density){
    const P=f.P;
    // The light edge is painted first. Additional lifts bring in intact bundles of finer marks.
    const r=toss('filbert');
    let starts=[];
    for(let i=0;i<262;i++){
      let x=-398+719*r(),u=r(),q=-1+.92*pow(u,1.3);
      let l=min(390-x,28+134*r()),thick=1.4+5.5*r()**2;
      const s=r(),y0=q+.09*sin(x*.018+q),arc=.025+.028*cos(x*.026);
      let v=k((density-i)*.21),strength=(.35+.55*r())*v;
      let color=i%4===3?P.jade:(s>.83?P.spray:P.celadon);
      const amount=4+floor(r()*5);
      let bundle=(u,off)=>w.skin(x+u*l,y0-arc*sin(u*PI)+off);
      if(v>0){
        let pts=sample(9,z=>bundle(z,0));
        wool(g,pts,A(color,strength*.16),thick*1.65)
      }
      for(let j=0;j<amount;j++){
        let offset=(j-amount*.5)*thick*.0042;
        let a=.32*r(),b=1-.33*r(),hair=.28+1.67*pow(r(),2),alpha=r();
        if(v<=0)continue;
        let pts=sample(6,z=>bundle(z,offset),a,b);
        wool(g,pts,A(color,strength*(.19+.69*alpha)),hair)
      }
      starts.push([x,y0,l,v])
    }
    // A translucent cold glaze breaks the lit bristles where the whale rolls away.
    for(let j=0;j<95;j++){
      let [x,y,l,v]=starts[j];
      let a=w.skin(x,y+.13),b=w.skin(min(393,x+l),y+.02);
      comet(g,...a,...b,2.8+r()*16,A(P.night,.13+.26*r()),4)
    }
  }

  function jaw(g,w,P,t){
    const ridge=x=>.985-.622*E(-181,139,x)-.268*E(105,343,x)+.075*E(328,391,x);
    const p=(x,v,offset=0)=>w.pos(x,shell(x,L(ridge(x),1,v))+offset);
    let lo=sample(116,x=>p(x,0),-182,393);
    const mandible=path(lo.concat(w.belly));
    paint(g,mandible,grad(g,...w.pos(-140,35),...w.pos(372,81),
      [0,'#265157'],[.23,'#508384'],[.53,'#8FB1A8'],[.78,'#CCDBC5'],[1,'#D2E8D6']));
    clip(g,mandible,()=>{
      let r=toss(712);
      for(let i=0;i<312;i++){
        let x=r()*510-168,y=r(),x1=min(393,x+16+67*r());
        comet(g,...p(x,y),...p(x1,y-.02),.67+r()**2*6.1,A(i%2?P.spray:P.pine,.08+r()*.27),r()*7-2)
      }
      for(let j=1;j<=14;j++){
        let u=j/15,Y=pow(u,1.12),start=-156+65*u+11*sin(j*4.33),end=394-54*u*u;
        let groove=v=>Y+.124*sin(PI*Y)*sin(PI*v)-.23*u*sin(v*PI*1.4-.8)+.0042*sin(v*15+j);
        let fold=(v,y=0)=>p(L(start,end,v),groove(v),y);
        ribbon(g,v=>fold(v),v=>(.21+2.31*pow(max(0,sin(v*PI)),.54))*(1-.35*u),A(P.deep,.65),48);
        wool(g,sample(46,v=>fold(v,1.68)),A(P.spray,.75),1.17);
        if(j%2===0)wool(g,sample(29,v=>fold(v,2.68),.47,.91),A(P.spray,.51),.62)
      }
      for(let j=0;j<338;j++){
        let x=r()*505-123,brightness=.2+.6*noise(x*.038,1);
        let u=.95-.29*r()**3;
        oval(g,...p(x,u),1+r()**2*9,.5+4*r(),A(P.deep,brightness*.67),w.angle(x)+r()*.6-.41)
      }
      // A flash from the surface catches the grooves on the underside.
      stain(g,...w.pos(212,78),108,38,w.angle(189),P.spray,.19+.14*cos(t*2.28));
    });
    let lip=x=>w.pos(x,3.7+27*(1-E(127,347,x))-.071*(x-335)*E(336,391,x));
    ribbon(g,v=>lip(L(133,392,v)),v=>2+5.4*pow(sin(PI*v),.68),P.night,60);
    wool(g,sample(44,x=>{let [a,b]=lip(x),q=w.angle(x);return [a-4*sin(q),b+4*cos(q)]},163,390),P.spray,1.6);
    wool(g,sample(47,x=>{let [a,b]=lip(x),q=w.angle(x);return [a+4*sin(q),b-4*cos(q)]},142,381),A(P.jade,.74),1.74);
    // Irregular white jaw markings are stable in the animal's material coordinates.
    const r=toss(78943);
    for(let j=0;j<435;j++){
      let x=64+r()*333,y=r()**2.2,roll=r();
      let side=roll>.68?P.deep:P.spray,q=ridge(x)-y*.22+.035;
      let [a,b]=w.skin(x,q);
      oval(g,a,b,.43+r()**3*4,.35+r()**2*1.84,A(side,.32+r()*.66),w.angle(x)+r()*.4)
    }
  }
  function details(g,w,P,t){
    let r=toss(921);
    // Rostral ridges and tubercles.
    for(let j=0;j<3;j++){
      const off=j*.217;
      let q=x=>w.skin(x,-.98+off+.21*E(234,394,x)-.025*sin(x*.043+j));
      wool(g,sample(29,q,218,384),A(P.mist,.46),1.23);
      for(let i=0;i<8;i++){
        let x=244+i*18+r()*15,sz=1+3*r(),a=w.angle(x),[px,py]=q(x);
        oval(g,px,py,sz*1.6,sz,A(P.deep,.84),a);
        oval(g,px+sz*.55*sin(a),py-sz*.55*cos(a),sz*1.43,sz*.34,A(P.spray,.85),a-.31)
      }
    }
    // Mineral flecks cluster at the shoulder, under the flukes and along the jaw.
    for(let i=0;i<1490;i++){
      let x=-396+779*r(),q=2*r()-1;
      let m=noise(x*.023,q*5.4)+.54*noise(x*.074,q*12.2);
      if(m<.26)continue;
      let [px,py]=w.skin(x,q);
      let s=.34+pow(r(),3)*2.48;
      oval(g,px,py,s*1.68,s*.73,A(i%4?P.mist:P.spray,.1+(m-.21)*.57),w.angle(x)+.33*r())
    }
    local(g,...w.pos(124,15),w.angle(124),1,1,()=>{
      stain(g,0,0,33,21,.04,P.night,.88);
      comet(g,-34,-4,39,-7,2.9,P.jade,-12);
      comet(g,-18,6,25,7,2.1,P.mist,6);
      oval(g,0,0,10.4,6.6,'#031822',.09,A(P.mist,.74),1.27);
      const wink=1-.85*G((t-4.77)/.09);
      oval(g,1.6,0,5.8,5.65*wink,'#C4B481');
      oval(g,2.2,0,4.4,4.53*wink,'#041522');
      oval(g,3.8,-1.8*wink,1.68,1.54*wink,P.star);
      oval(g,-.5,2*wink,.95,.64*wink,P.celadon)
    });
    // Scars catch the skylight for a few millimetres each.
    for(let j=0;j<22;j++){
      let x=-296+481*r(),q=-.6+r()*.7;
      for(let a=0;a<3;a++){
        let u=x+3*a,v=q-.02*a;
        comet(g,...w.skin(u,v),...w.skin(u+10+r()*15,v-.23),1.2,A(P.spray,.15+r()*.43),2)
      }
    }
  }
  function whale(g,f,w,density){
    if(w.y>1535)return;
    const P=f.P;
    tail(g,f,w);fin(g,f,w,false);dorsal(g,w,P);
    paint(g,w.shape,P.deep);f.target(w.shape);
    clip(g,w.shape,()=>{
      glazing(g,w,P);
      f.signature(()=>rake(g,f,w,density));
      jaw(g,w,P,f.t);details(g,w,P,f.t);
      wool(g,w.top.slice(12),A(P.spray,.46),5.3);
      wool(g,w.belly.slice(0,-12),A(P.spray,.62),4.1)
    });
    wool(g,w.top.slice(12),P.celadon,1.29);
    wool(g,w.belly.slice(0,-12),A(P.spray,.88),1.2);
    fin(g,f,w,true);
    // Wet brush bridging the flexing tail root and both lobes.
    local(g,...w.fluke,w.tailA,1,w.span,()=>{
      for(let s of [-1,1]){
        for(let j=0;j<8;j++){
          let b=w.angle(-390)-w.tailA;
          let v=s*(3+j*1.64),u=19;
          comet(g,u*cos(b)-v*sin(b),u*sin(b)+v*cos(b),-46-sin(j*19)*11,s*(3+j*3),2.1+j*.27,A(j%3?P.pine:P.mist,.52),s*6)
        }
      }
    });
    // Breaking rim light, coloured by reflected seawater.
    let r=toss('rim');
    g.save();g.globalCompositeOperation='lighter';
    for(let i=0;i<107;i++){
      let x=-378+733*r(),q=.55+.45*sin(f.t*2.45+.022*x);
      let a=w.skin(x,-1),b=w.skin(x+12,-1);
      comet(g,...a,...b,1.6+3*r(),A(P.star,q*.51),.12);
      if(i%7===0)light(g,...a,30,24,P.celadon,.25*q)
    }
    g.restore()
  }

  

  // Waves striking the water, first from underneath, then from above.
  // [release, x, half-width, throw, duration of jet, opacity, fine spray count]
  const impulses=[
    [.42,352,42,175,.59,.32,276],
    [1.125,351,65,531,.71,.84,1220],
    [1.66,359,99,438,.79,.67,1020],
    [2.56,302,43,404,.51,.60,530],
    [3.02,190,22,325,.34,.53,260],
    [2.96,418,23,351,.33,.53,276],
    [5.115,979,58,690,.66,.92,1420],
    [5.352,895,112,572,.83,.81,1280],
    [5.78,811,72,548,.69,.70,937],
    [6.27,768,49,450,.42,.69,631],
    [6.54,588,22,394,.36,.53,317],
    [6.75,864,25,412,.32,.50,361]
  ];
  function pressure(g,f,t,front){
    let P=f.P;
    for(let j=0;j<impulses.length;j++){
      const [at,x0,half,strength,dur,opacity]=impulses[j],d=t-at;
      if(d<-.16||d>dur+1.76)continue;
      const glow=E(-.16,.16,d)*E(dur+1.76,dur*.66,d)*opacity,wide=half+81*k(d*2)+94*d;
      const base=SEA+(front?8:-2);
      g.save();g.globalCompositeOperation='lighter';
      light(g,x0,base-7,wide*1.26,42+strength*.17,'#5EDEBF',glow*.29,.31);
      light(g,x0,base-6,wide*1.05,21,P.spray,glow*.29,.32);
      g.restore();
      // Foam line and spreading impact rings.
      const r=toss(643+j);
      for(let i=0;i<(front?188:122);i++){
        let u=r()*2-1,ang=r()*TAU,h=8+r()*51;
        let x=x0+wide*u+13*cos(ang+t*3),y=base+(front?1:-1)*h*(.18+.58*r())*(1-u*u)+4*sin(u*31+t*3.2);
        let a=glow*(1-u*u)*(.30+.70*sq(cos(i+t*4)));
        let b=.43+2*r(),l=2+r()**2*54*(.28+k(d));
        comet(g,x-l,y,x+l,y+r()-.5,b,A(i%4?P.spray:P.star,a),1.2*sin(i*2.4))
      }
      if(!front)continue;
      for(let s of [-1,1])for(let ring=0;ring<3;ring++){
        let phase=d-ring*.11;
        if(phase<0)continue;
        let D=half+174*phase;
        let points=sample(33,u=>[x0+s*D*sin(PI*.5*u),SEA+cos(PI*.5*u)*D*.17+2*sin(61*u+4*t+j)+6]);
        wool(g,points,A(P.celadon,.59*glow*(1-.24*ring)),1.95-.47*ring)
      }
    }
  }
  function sprayBank(){
    const r=toss('breaking spray');
    let rop=[],mist=[];
    impulses.forEach(([at,x0,w,speed,dr,amp,count],j)=>{
      for(let s of [-1,1]){
        let size=4+floor(count/226);
        for(let a=0;a<size;a++){
          let q=a/size,birth=at+dr*(r()*.39+.11*q),duration=dr*(.54+r()*.61);
          let x=x0+s*w*(.23+r()*.96),y=SEA+r()*13-8;
          let vx=s*speed*(.21+q*.46+r()*.16),vy=speed*(.87-.24*q+r()*.24);
          let grav=455+r()*164,seed=r()*8;
          rop.push({j,x,y,birth,duration,vx,vy,grav,amp:amp*(.61+r()*.46),seed,s,
            front:r()<.41,width:(14+27*r())*(.42+speed/1110),thrust:r()*.24+.14})
        }
      }
      for(let i=0;i<count;i++){
        let s=i%2?1:-1,q=r(),x=x0+s*w*(.24+r()*.97),y=SEA+r()*22-12;
        let angle=.09+1.14*q,speed0=speed*(.34+.97*r()**.79);
        mist.push({x,y,birth:at+dr*r(),vx:s*speed0*sin(angle),vy:speed0*cos(angle),grav:398+r()*235,
          size:.27+2.32*r()**3,bright:(.26+.74*r())*amp,front:r()<.31,tw:r()*7,spark:r()>.978})
      }
    });
    return {rop,mist}
  }
  function shreds(g,f,t,front){
    const P=f.P,{rop,mist}=f.memo('spray',sprayBank);
    for(let jet of rop){
      const {x,y,birth,duration:dr,vx,vy,grav,amp,seed,s,thrust}=jet;
      let age=t-birth;
      if(jet.front!==front||age<=.001||age>dr+1.14)continue;
      let fade=E(0,.07,age)*E(dr+1.08,dr*.77,age)*amp;
      let tail=max(0,age-dr),width=jet.width*fade;
      let basis=u=>{
        let d=L(tail,age,u),w=(age-d)/dr;
        return [x+vx*d*(1+w*thrust*.75)+s*12*w,y-vy*(1-w*thrust)*d+grav*d*d*.5]
      };
      let point=(u,q=0)=>{
        const [X,Y]=basis(u),wh=width*pow(1.04-u,.84)*(.96+.21*sin(seed+17*u)+.10*cos(43*u+t*5));
        return [X+wh*q+s*sin(u*5+seed)*5*u,
                Y+q*wh*.34+2*sin(u*19+t*3+seed)+1.78*sin(u*33+seed+t*4)]
      };
      let low=sample(32,u=>point(u,-.81)),hi=sample(32,u=>point(u,.74));
      let edge=path(low.concat(hi.slice().reverse()));
      paint(g,edge,grad(g,...basis(0),...basis(1),A(P.jade,.06*fade),A(P.celadon,.38*fade),A(P.spray,.31*fade)));
      wool(g,hi,A(P.spray,.67*fade),1.53);
      wool(g,low,A(P.celadon,.54*fade),.84);
      let r=toss(seed);
      for(let i=0;i<12;i++){
        let q=1.64*r()-.82,u0=.68*r(),u1=u0+(1-u0)*(.22+.77*r());
        const pts=sample(8,u=>point(u,q),u0,u1);
        wool(g,pts,A(i%4?P.spray:P.mist,(.23+.49*r())*fade),.26+1.8*r()**3)
      }
      for(let i=0;i<31;i++){
        let v=.26+.73*r(),q=r()*2.86-1.43,a=r();
        let [X,Y]=point(v,q);
        let dist=1+r()*age*18;
        oval(g,X+dist*cos(seed+i),Y+dist*sin(seed+i),.63+2.84*a*a,.29+r()*.87,A(P.spray,(.31+.66*r())*fade),atan2(-vy+grav*age,vx))
      }
    }
    for(let p of mist){
      let d=t-p.birth;
      if(front!==p.front||d<=0||d>3.8)continue;
      let y=p.y-p.vy*d+p.grav*d*d*.5;
      if(y>SEA+16)continue;
      let x=p.x+p.vx*d*(1-.08*d);
      if(x<-127||x>1414)continue;
      let vx=p.vx*(1-.16*d),vy=p.grav*d-p.vy,sz=p.size;
      let speed=hypot(vx,vy);
      let fade=E(SEA+18,SEA-31,y)*E(3.32,1.86,d)*p.bright*(.62+.38*sq(sin(3.38*t+p.tw)));
      if(fade<.03)continue;
      g.globalAlpha=fade;
      if(p.spark)jewel(g,x,y,1.12+sz*.72,P.star,.98);
      else oval(g,x,y,sz*(1+speed*.0028),sz*.68,p.tw<2?P.celadon:P.spray,atan2(vy,vx))
    }
    g.globalAlpha=1
  }
  // A falling bead remembers the position and velocity of the exact point on the skin it left.
  function sheddings(){
    let out=[],r=toss('salt'),w0=rig(1),w1=rig(1+1/60);
    for(let i=62;i<=382;i++){
      w0=w1;w1=rig(i/60);
      if(i>335&&i%3)continue;
      let count=i<245?23:9;
      for(let j=0;j<count;j++){
        const tail=j%5===1,x=r()*792-402,q=(j%4===0?-1:1)*(.86+.13*r()),s=j%2?1:-1;
        let getter=w=>tail?w.tip(s):w.skin(x,q);
        let [a,b]=getter(w0),[X,Y]=getter(w1);
        if(Y>SEA+3||(!tail&&i>302))continue;
        let a0=.15+r()*.58;
        const vx=(X-a)*60*a0+128*(r()-.5),vy=(Y-b)*60*a0+39+68*r();
        out.push({x:X,y:Y,t:i/60,vx,vy,grav:331+233*r(),size:.32+1.75*r()**2,tw:r()*7,
          trail:r()**2,alpha:.37+.63*r(),front:r()<.66})
      }
    }
    return out
  }
  function dripping(g,f,t,front){
    if(t<1.07||t>7.52)return;
    let P=f.P;
    for(let p of f.memo('skin beads',sheddings)){
      let d=t-p.t;
      if(p.front!==front||d<0||d>1.69)continue;
      let y=p.y+p.vy*d+.5*p.grav*d*d;
      if(y>SEA)continue;
      let vy=p.vy+p.grav*d,x=p.x+p.vx*d;
      let alpha=p.alpha*E(SEA,SEA-36,y)*E(1.69,.96,d)*(.67+.33*sin(p.tw+t*4.1));
      g.globalAlpha=k(alpha);
      let D=(.005+.065*p.trail)*E(.0,.09,d);
      if(p.trail>.29)comet(g,x,y,x-D*p.vx,y-D*vy,p.size*.8,P.celadon);
      if(p.tw>6.84)jewel(g,x,y,p.size,P.star,.87);
      else oval(g,x,y,p.size,p.size*(1+.0024*abs(vy)),P.spray,-atan2(p.vx,vy))
    }
    g.globalAlpha=1
  }

  

  // The Milky Way is an inclined, growing disc. The dust and the moving stars share
  // polar coordinates so that it is the arriving drops that illuminate the dust lanes.
  const GX=654,GY=278,INCLINE=.534,TILT=-.428,DISK=1024;
  const armPhi=r=>1.814*Math.log(793/(r+74));
  const turn=t=>.092*(9.91-t)+.74*E(8.85,5.56,t);
  function spiralPaper(){
    const r=toss(71854);
    return image(DISK*2,DISK*2,(d,i,u,v)=>{
      let x=u-DISK,z=v-DISK,R=hypot(x,z);
      if(R>DISK-1)return;
      // Split arms, extended knots and occluding filaments. Never sample fresh noise per frame.
      let a=atan2(z,x),q=a-armPhi(R);
      let n=fb(x*.0037,z*.0037,5),m=fb(x*.014+1+n*1.9,z*.014+n,5);
      let m0=fb(x*.068+n*4,z*.068+m,4),powder=.54*n+.61*m+.37*m0;
      let bend=(.28*n+.12*m+.054*m0+.036*sin(R*.024+3*a));
      let N=R/(38+.122*R);
      const arm=G(sin(q+bend)*N);
      const echo=G(sin(q+bend+.51-.12*cos(a+R*.014))*N*1.37);
      const fog=G(sin(q+.15*n)*N*.45);
      let broad=G((R-205)/499),core=G(R/127),knot=G(R/31);
      let dark=G(sin(q+bend*1.42-.27-.12*m)*N*1.68);
      let wisps=G(sin(q-.08+.27*m+.1*n)*N*3.12);
      let mass=k(.78+1.92*powder,0,1.85);
      let dust=(.36*arm+.19*echo+.103*fog+.025)*(.32+mass*mass*.96)*(.64+.36*broad);
      let block=(1-.89*dark*E(20,121,R))*(1-.71*wisps);
      let detail=(r()+r()-1)*.21;
      let L=(dust*(.78+.57*E(-182,366,x))*(1+detail)*block+core*(.32+.22*n+.13*m0)+knot*.43)*E(1022,586,R);
      let blue=G((R-512)/300);
      d[i]=L*(131+137*core+61*arm-35*blue);
      d[i+1]=L*(206+9*core+18*fog);
      d[i+2]=L*(196+47*blue+18*echo-56*core);
      d[i+3]=255
    })
  }
  function seeds(){
    const r=toss('salt milky way'),a=[];
    const tailTrack=Array.from({length:69},(_,i)=>{const w=rig(3.04+i/30);return [w.tip(-1),w.tip(1)]});
    const bell=()=>r()+r()+r()+r()-2;
    for(let i=0;i<23800;i++){
      const diffuse=i%7===0,arc=i%2?PI:0;
      let radius=6+943*r()**.93;
      let phi=armPhi(radius)+arc+(i%5===0?-.47:0)+bell()*(.083+31/(radius+55))*(diffuse?9:1.44);
      let dust=noise(radius*.026,cos(phi)*5),R=max(0,radius+27*bell());
      phi+=.069*dust;
      let size=.31+1.17*r()**3;
      let spark=(i%293===0);
      if(spark)size=1.16+1.62*r();
      let phase=r()*TAU;
      let tx=R*cos(phi),tz=R*sin(phi),z=bell()*(diffuse?86:21);
      const early=i%11===0;
      let x,y,vx,vy,birth;
      if(early){
        let s=i%3===0?1:0,slot=floor(r()*65);
        birth=3.04+(slot+r())/30;
        const p=tailTrack[slot][s],p1=tailTrack[slot+1][s];
        x=p[0]+4*bell();y=p[1]+6*bell();
        vx=12*(p1[0]-p[0])+bell()*161+35;
        vy=-12*(p1[1]-p[1])+160+186*r()
      }else{
        birth=5.13+r()*(.94+.58*radius/960);
        x=978-208*E(5.17,6.29,birth)+bell()*(67+52*r());
        y=SEA-7+10*r();
        vx=(tx*.31-112)+bell()*332;
        vy=631+425*r()
      }
      let arrival=max(birth+1.02,6.42+2.23*radius/942+.75*r());
      a.push({x,y,tx,tz,z,birth,arrival,vx,vy,early,size,spark,phase,radius,canal:i%3===1,side:(i%8<6?-1:1),
        grav:early?271:449,alpha:(.37+r()*.63)*(diffuse?.71:1)*E(1005,772,radius),
        type:i%12,tail:.38+.63*r()})
    }
    return a
  }
  function dustLight(g,f,t){
    if(t<6.21)return;
    const P=f.P;
    const galaxy=f.memo('dust field',spiralPaper);
    let d=turn(t),reach=(t-6.21)*372;
    let pulse=E(6.21,7.31,t),flare=G((t-7.07)/.34);
    // A front of luminous condensate travels outwards as the spray reaches orbit.
    let map=galaxy;
    if(reach<DISK+256){
      const width=min(2048,2*Math.ceil(reach+139));
      map=surface(width,width,c=>{
        c.translate(width*.5,width*.5);
        let halo=c.createRadialGradient(0,0,max(0,reach-291),0,0,reach+139);
        halo.addColorStop(0,'#fff');halo.addColorStop(.46,'rgba(255,255,255,.60)');halo.addColorStop(1,'rgba(255,255,255,0)');
        c.fillStyle=halo;c.fillRect(-width*.5,-width*.5,width,width);
        c.globalCompositeOperation='source-in';
        c.drawImage(galaxy,-DISK,-DISK)
      })
    }
    g.save();g.globalCompositeOperation='lighter';
    g.translate(GX,GY);g.rotate(TILT);
    g.globalAlpha=k(.88*pulse+.12*flare);
    light(g,0,0,713,359,'#2D8090',.31,.37);
    light(g,0,0,352,168,P.celadon,.25,.24);
    light(g,0,0,157,77,P.star,.34+.19*flare);
    g.save();g.scale(1,INCLINE);g.rotate(d);g.drawImage(map,-map.width*.5,-map.height*.5);g.restore();
    g.globalAlpha=pulse;
    light(g,0,0,218,18,P.star,.21+.31*flare);
    light(g,0,0,71,127,P.celadon,.08+.21*flare);
    g.restore()
  }
  function movingStars(g,f,t){
    if(t<3.04)return;
    let bank=f.memo('seeds',seeds),P=f.P,orbit=turn(t);
    const c=cos(TILT),s=sin(TILT);
    g.save();g.globalCompositeOperation='lighter';
    for(let p of bank){
      if(t<p.birth)continue;
      let d=t-p.birth,T=p.arrival-p.birth,q=k(d/T),pull=E(.18,1,q);
      // Before capture each bead follows its release tangent under gravity.
      let tm=d<.82?d:.82+.37*(1-exp((.82-d)/.37));
      let bx=p.x+p.vx*tm,by=p.y-p.vy*tm+.5*p.grav*tm*tm;
      if(p.canal&&!p.early){
        const fL=1.53+.15*sin(p.phase*2.9),u=k(d/fL);
        const q0=channel(u,p.x,p.side,(p.phase-PI)/PI);
        bx=q0[0];by=q0[1];
        pull=E(.54,1,k(d/min(T,2.16)))*(.32+.68*E(.23,.89,q))
      }
      let angle=orbit+(1-E(.31,1,q))*(p.early?.49:.92);
      let cc=cos(angle),ss=sin(angle);
      let xx=p.tx*cc-p.tz*ss,zz=(p.tx*ss+p.tz*cc)*INCLINE;
      let ax=GX+xx*c-zz*s,ay=GY+xx*s+zz*c+p.z;
      let x=L(bx,ax,pull),y=L(by,ay,pull);
      if(x<-180||x>1540||y<-250||y>SEA+6)continue;
      const twinkle=.79+.21*cos(p.phase+t*3.82);
      const a=p.alpha*twinkle*E(0,.08,d)*L(p.early?.58:p.canal?.33:.105,.83,E(.43,.93,q));
      const size=p.size*(.78+.24*E(.57,1,q));
      g.globalAlpha=k(a);
      const col=p.type<2?P.star:p.type<7?P.spray:p.type<9?P.mist:P.celadon;
      if(p.spark){
        jewel(g,x,y,size*(.88+.24*sin(p.phase+4*t)),col,.96)
      }else if(q<.9&&p.size>.77){
        // Tapered droplets straighten along the orbit and finish as tiny brush points.
        let vh=6*q*(1-q)/T;
        let vx=(ax-bx)*vh+(1-pull)*p.vx,vy=(ay-by)*vh+(1-pull)*(p.grav*tm-p.vy);
        let norm=hypot(vx,vy),length=min(22,.024*norm)*p.tail*E(.91,.56,q);
        if(norm>1&&length>.23)comet(g,x,y,x-vx/norm*length,y-vy/norm*length,size*1.39,col);
        else{g.fillStyle=col;g.fillRect(x,y,size,size)}
      }else{
        g.fillStyle=col;g.fillRect(x-size*.5,y-size*.5,size,size)
      }
    }
    g.restore()
  }

  

  function channel(u,x0,s,z){
    // Horizontal deflection by the rolling sheet. At release gravity dominates y.
    const wave=sin(PI*u),width=1+z*.28;
    const reach=s<0?278:175;
    let x=L(x0,GX+s*(43+31*z),u)+s*reach*width*wave+34*sin(TAU*u+z)*wave;
    let y=SEA-(SEA-GY)*u*(1.77-.77*u)+z*(34*u+31*wave)+26*s*sin(u*TAU);
    return [x,y]
  }
  function phosphor(g,f,t){
    if(t<5.12||t>8.03)return;
    let P=f.P;
    // The dense centre of each jet keeps some water in it. The thinner edges break
    // into a handful of glowing stars before the rest of the powder settles.
    let bank=toss('updraft');
    g.save();g.globalCompositeOperation='lighter';
    for(let j=0;j<17;j++){
      let s=j%5<3?-1:1;
      let z=bank()*1.71-.95,birth=5.12+bank()*.69,duration=.39+.59*bank();
      let x0=995-155*E(5.1,5.89,birth)+48*z;
      let fly=1.39+.29*bank(),phase=8*bank(),width=16+34*bank();
      let u0=max(0,(t-birth-duration)/fly),u1=min(1,(t-birth)/fly);
      if(u1<=u0)continue;
      let fade=E(.0,.27,u1-u0)*E(1,.78,u0)*E(.0,.15,u1)*(.34+.22*sin(j*3));
      let r=toss(723+j);
      const centre=(u,h)=>{
        let [x,y]=channel(u,x0,s,z);
        let h0=h*(.62+.49*sin(PI*u))*(.87+.16*sin(phase+20*u)+.117*sin(37*u+t));
        return [x+h0+.083*h*cos(66*u+phase),y-s*h0*.41+7*sin(31*u+phase)+.18*h*sin(41*u)]
      };
      for(let n=0;n<26;n++){
        let u=L(u0,u1,(n+.4)/26),a=sin((n+.41)/26*PI);
        let [x,y]=centre(u,0);
        const radius=30+width*(.31+u);
        light(g,x,y,radius*1.1,radius*1.33,P.jade,fade*.067*a,.3)
      }
      for(let h=0;h<13;h++){
        let offset=(r()-.5)*width,v0=r()*.74,v1=v0+(.12+r()*.64)*(1-v0);
        let pts=sample(11,u=>centre(u,offset),L(u0,u1,v0),L(u0,u1,v1));
        wool(g,pts,A(h%3?P.celadon:P.spray,fade*(.13+r()*.36)),.32+pow(r(),3)*2.17)
      }
      for(let m=0;m<194;m++){
        let v=r(),u=L(u0,u1,v),q=(r()+r()-1);
        let [x,y]=centre(u,q*width),[x1,y1]=centre(u-.008,q*width);
        let radius=.36+r()**3*1.75;
        let glow=fade*pow(sin(PI*v),.56)*(.7+.8*r());
        if(m%39===0)jewel(g,x,y,1.8+radius*.46,P.star,glow);
        else if(m%4===0)comet(g,x,y,x1,y1,radius,A(P.spray,glow));
        else oval(g,x,y,radius,radius*.75,A(m%3?P.celadon:P.spray,glow))
      }
    }
    g.restore()
  }
  function flukePath(){
    let knots=[];
    for(let j=0;j<=194;j++){
      const w=rig(2.8+j/60);knots.push([w.tip(-1),w.tip(1)])
    }
    return knots
  }
  function streaming(g,f,t){
    if(t<2.91||t>6.48)return;
    const P=f.P,knots=f.memo('tips',flukePath);
    const r=toss(44);
    g.save();g.globalCompositeOperation='lighter';
    for(let s=0;s<2;s++){
      let phase=(s?.87:1);
      const at=(j,z)=>{
        const age=.81*j,time=t-age,u=k((time-2.8)*60,0,192.99),i=floor(u),a=knots[i][s],b=knots[i+1][s];
        let x=L(a[0],b[0],u-i),y=L(a[1],b[1],u-i);
        x+=age*(25*z+14*sin(z+2*t))+5*j*sin(31*j+4*t+z);
        y+=age*(109*age+16*z+6*cos(5*z+4*t));
        return [x,y]
      };
      let strength=phase*E(2.96,3.58,t)*E(6.18,5.08,t);
      for(let j=0;j<18;j++){
        let z=r()*3.3-1.65,v0=.07+r()*.37,v1=.31+.62*r();
        let points=sample(23,u=>at(u,z),v0,v1);
        let a=strength*(.064+.29*r())*E(SEA+32,SEA-51,points.at(-1)[1]);
        wool(g,points,A(j%4?P.celadon:P.spray,a),.36+2.4*r()**3)
      }
      for(let j=0;j<244;j++){
        let birth=2.99+j/94;
        let unit=(t-birth)/.81;
        let z=r()*6-3,sz=.24+2.53*r()**4;
        if(unit<0||unit>1)continue;
        let [x,y]=at(unit,z);
        let a=E(0,.12,unit)*E(1,.51,unit)*E(SEA,SEA-40,y)*(.85-.31*abs(z/3));
        if(j%18===0)jewel(g,x,y,1.6+sz*.43,P.star,a);
        else oval(g,x,y,sz,sz*.75,A(P.spray,a))
      }
      let [x,y]=at(.0,0);
      light(g,x,y,39,43,P.spray,strength*.64)
    }
    g.restore()
  }
  function spindrift(g,f,t){
    const P=f.P;
    // Thin mist over distant swells. Only the narrow strip that scatters light is painted.
    let r=toss(497);
    for(let i=0;i<68;i++){
      let x=r()*1710-219+sin(t*.63+i)*14,y=H-4+11*(r()-.38);
      let w=83+127*r(),h=8+29*r();
      stain(g,x,y,w,h,0,i%3?P.mist:P.slate,.054+.093*r())
    }
    for(let i=0;i<48;i++){
      let x=r()*1690-214+t*4,y=H-r()**2*61;
      let w=30+309*r();
      comet(g,x,y,x+w,y-3,r()*4+.57,A(P.mist,.036+r()*.107),6*sin(i))
    }
  }
  function tooth(){
    const r=toss('milled paper');
    return image(1200,1200,(d,i,x,y)=>{
      let n=96*(r()+r()+r()-1.5)+37*noise(x*.32,y*.47);
      d[i]=d[i+1]=d[i+2]=127+n;d[i+3]=255
    })
  }

  // RENDER ORDER
  function frame(g,f){
    const t=f.t,b=lens(t),w=rig(t),v=f.bind(k((SEA-w.y)/(SEA-PEAK)));
    if(f.frame===0){f.memo('dust field',spiralPaper);f.memo('seeds',seeds);f.memo('skin beads',sheddings)}
    // Initialise immutable inks before compositing. A cold start and a seek have
    // the same sequence of main-canvas operations, including the thin offshore lines.
    f.memo('cold press',skyPaper);f.memo('rows',oceanRows);
    f.memo('spray',sprayBank);f.memo('grain',tooth);
    g.save();g.translate(600,b.y);g.scale(b.s,b.s);g.translate(-b.cx,-SEA);
    sky(g,f,t,b);
    dustLight(g,f,t);
    movingStars(g,f,t);
    waves(g,f,t,false);spindrift(g,f,t);
    const distant=E(5.16,7.45,t);
    light(g,GX,H,388,63,f.P.celadon,.082+.17*distant);
    phosphor(g,f,t);streaming(g,f,t);
    pressure(g,f,t,false);shreds(g,f,t,false);dripping(g,f,t,false);
    whale(g,f,w,v);
    waves(g,f,t,true);
    dripping(g,f,t,true);shreds(g,f,t,true);pressure(g,f,t,true);
    g.restore();
    g.save();g.globalAlpha=.135;g.globalCompositeOperation='soft-light';g.drawImage(f.memo('grain',tooth),0,0);g.restore()
  }
  return frame
})();
function draw(g,f){Tide(g,f)}
