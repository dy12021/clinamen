// 花信钟 · an original automaton for a single engraved plate
// Horizontal ruler 1200. z points towards the viewer. All articulated
// parts derive from the unwrapped phase of a 24-tooth wheel.
const BLOOM = (()=>{
  const {cos,sin,hypot,atan2,sqrt,PI,abs,max,min,pow,exp,floor}=Math;
  const {TAU,clamp,mix,ease,rand,tint,alpha,paint,poly,line,oval,gradient,clip,stain,local,ribbon}=C;
  const hub=[600,1068], pitch=174, module=pitch/12, smallR=17*module/2;
  const face=[600,278], dialR=451;
  const cams=[
    // pole   target    blade   lift   open    duration  tilt   pitch  family
    [203,1095, 232,761, 142,   1.15,  1.97,   1.32,   -.54, .91,  0],
    [289,1117, 313,466, 169,   2.14,  3.12,   1.50,   -.29,1.11,  1],
    [921,1114, 889,434, 158,   3.28,  4.27,   1.47,    .47, .74,  2],
    [1008,1100, 981,734, 156,   4.60,  5.38,   1.44,    .70,1.12,  3],
    [753,1070, 600,650, 226,   5.62,  6.82,   2.31,    .06,1.23,  4]
  ];
  const at=(g,x,y,a,fn)=>local(g,x,y,a,1,1,fn);
  const rot=(g,a,fn)=>at(g,0,0,a,fn);
  const dot=(g,x,y,r,c,edge,b)=>oval(g,x,y,r,r,c,0,edge,b);
  const ring=(g,x,y,r,c,w)=>dot(g,x,y,r,null,c,w);
  const radial=(r,a)=>[r*cos(a),r*sin(a)];
  const mark=(g,pts,c,w)=>poly(g,pts,null,c,w,false);
  function arc(g,x,y,r,a,b,c,w){
    if(w<=0||r<=0)return;
    g.beginPath();g.arc(x,y,r,a,b);g.strokeStyle=c;g.lineWidth=w;g.stroke()
  }
  function diamond(g,x,y,r,h,c,theta=0){
    at(g,x,y,theta,()=>poly(g,[[0,-h],[r,0],[0,h],[-r,0]],c))
  }
  function star(g,x,y,r,c,slant=0){
    local(g,x,y,slant,r,r,()=>paint(g,'M0 -1.58 Q.055 -.08 1 0 Q.055 .075 0 1.58 Q-.05 .08 -1 0 Q-.05 -.08 0 -1.58',c))
  }
  function sweep(g,x,y,r,a,len,w,color){
    ribbon(g,u=>[x+r*cos(a+len*u),y+r*sin(a+len*u)],u=>w*pow(max(0,sin(u*PI)),.77),color,max(9,Math.ceil(abs(len)*18)))
  }
  function wash(g,x,y,r,c,k){
    const p=g.createRadialGradient(x,y,1,x,y,r);
    p.addColorStop(0,alpha(c,k));p.addColorStop(.35,alpha(c,k*.62));p.addColorStop(1,alpha(c,0));
    g.fillStyle=p;g.fillRect(x-r,y-r,r*2,r*2)
  }
  function grain(w,h,amount,seed){
    const rng=rand(seed);
    return C.surface(w,h,s=>{
      let img=s.createImageData(w,h),d=img.data;
      for(let i=0;i<d.length;i+=4){
        let s1=rng(),s2=rng(),a=(s1+s2-1),v=a>0?255:0;
        d[i]=d[i+1]=d[i+2]=v;d[i+3]=abs(a)*amount;
      }
      s.putImageData(img,0,0);
      for(let i=0;i<w*h/320;i++){
        const x=rng()*w,y=rng()*h,r=(rng()-.5)*PI;
        oval(s,x,y,.28+rng()*.45,.8+rng()*3.7,i%2?'#fdffe222':'#07212f19',r)
      }
    })
  }
  // Integral of the smooth-step speed ramps. The small reverse motion
  // is backlash before the first loading of the teeth.
  function integral(a,b,t){
    const u=clamp((t-a)/(b-a));
    return (b-a)*u*u*u*(1-u*.5)+max(0,t-b)
  }
  function theta(t){
    let z=-.038*ease(.025,.26,t)+1.52*integral(.22,1.25,t)
      -.97*integral(1.31,2.39,t)-.487*integral(8.37,9.83,t);
    for(const a of [2.86,4,5.13,6.62,7.67])z+=.236*(integral(a-.41,a,t)-integral(a,a+.41,t));
    return z
  }
  const omega=t=>(theta(t+.0005)-theta(t-.0005))/.001;
  const byPhase=(t,start,end)=>ease(theta(start),theta(end),theta(t));
  function camera(t) {
    const lift=ease(.56,3.72,t),slide=ease(2.72,5.06,t),settle=ease(4.93,7.01,t);
    const push=ease(7.4,10.9,t);
    const z=2.235+.066*ease(0,.95,t)-1.128*ease(.52,3.94,t)-.178*ease(2.98,6.72,t)+.043*push;
    const x=603-267*ease(.83,2.37,t)+292*slide-28*settle;
    const y=1048-367*lift-36*slide-42*settle-14*push;
    const roll=-.045+.078*ease(.18,2.84,t)-.057*slide+.024*settle;
    return {x,y,z,roll}
  }
  function plane(g,cam,parallax,fn){
    const scale=1+(cam.z-1)*parallax;
    local(g,600,600,cam.roll,scale,scale,()=>{
      g.translate(-600-(cam.x-600)*parallax,-600-(cam.y-600)*parallax);fn()
    })
  }
  // Distant skyline seen through the clear parts of the dial.
  function roofs(g,P,base,seed,far){
    const rng=rand(seed), c=far?tint(P.flow,P.glass,.13):tint(P.slate,P.verdigris,.23);
    let x=-120;
    while(x<1390){
      const w=18+rng()*50,y=base-rng()*79-21*sin(x*.022),spire=rng()<.22;
      const h=spire?69+rng()*110:12+rng()*35;
      g.fillStyle=c;g.fillRect(x,y,w+1,1050-y);
      if(spire){
        poly(g,[[x-5,y],[x+w*.26,y-h*.28],[x+w*.5,y-h],[x+w*.74,y-h*.28],[x+w+5,y]],c);
        line(g,x+w*.5,y-h-18,x+w*.5,y-h+3,c,1.5);dot(g,x+w*.5,y-h-4,2.6,c);
        line(g,x+w*.18,y-4,x+w*.45,y-h*.56,alpha(P.glass,.23),1)
      }else{
        poly(g,[[x-3,y],[x+w*.33,y-h],[x+w*.75,y-h],[x+w+3,y]],c);
        g.fillStyle=c;g.fillRect(x+w*.72,y-h-7,4,h+10)
      }
      for(let v=0;v<3;v++)for(let j=0;j<floor((w-4)/9);j++){
        if(rng()>.6)continue;
        g.fillStyle=far?alpha(P.vapour,.45):rng()<.35?P.pollen:P.glass;
        g.fillRect(x+6+9*j,y+10+v*16,2.5,4+rng()*6)
      }
      x+=w-1
    }
  }
  function sky(g,P){
    const rng=rand(456);
    g.fillStyle=gradient(g,0,-225,0,889,[0,P.iron],[.24,P.verdigris],[.51,P.flow],[.68,P.glass],[.8,P.vapour],[1,P.slate]);
    g.fillRect(-400,-400,2000,2400);
    stain(g,377,338,532,451,-.18,P.vapour,.43);
    // Long hand-cut streaks left in the plate.
    for(let i=0;i<255;i++){
      const x=rng()*1540-170,y=rng()*754-70,r=5+pow(rng(),3)*164;
      const b=r*(.007+.041*rng()),q=2+rng()*13;
      ribbon(g,u=>[x+r*u,y-b*u*sin(PI*u*.62)-q*u],u=>(.6+2.2*abs(sin(i)))*sin(PI*u),
        i%4?alpha(P.vapour,.06+rng()*.28):alpha(P.slate,.15),10)
    }
    // Large layered cloud bands with block cut channels.
    for(const [x,y,l,k] of [[-43,306,720,.24],[715,319,778,.30],[432,190,330,.15],[856,86,612,.22],[96,465,890,.36]]){
      for(let a=0;a<27;a++){
        const d=rng(),u0=d*.65, len=min(1-u0,.1+pow(rng(),2)*.92),w=1.2+pow(rng(),2)*6.3;
        const offset=(rng()-.5)*70*Math.sin(PI*d);
        ribbon(g,q=>{
          let u=u0+q*len;
          return [x+l*u,y-l*.14*u+offset+13*sin(u*8.6+1.4)+5*sin(u*13)]
        },q=>w*sin(q*PI),alpha(P.vapour,k*(.4+rng())))
      }
    }
    for(let i=0;i<930;i++){
      const x=rng()*1400-100,y=rng()*635-83;
      dot(g,x,y,pow(rng(),4)*1.8+.45,alpha(P.vapour,.2+.58*rng()))
    }
    for(let i=0;i<35;i++){
      const x=40+rng()*1120,y=rng()*458;
      star(g,x,y,1.9+4.3*pow(rng(),2),alpha(P.paper,.65),.12)
    }
    roofs(g,P,587,125,true);roofs(g,P,688,461,false);
    g.fillStyle=gradient(g,0,540,0,935,alpha(P.iron,0),P.iron,P.ebony);
    g.fillRect(-200,540,1650,1400)
  }
  function tower(g,P){
    const [cx,cy]=face,R=dialR;
    // Stone in the spandrels. Actual openings are subtracted from a single slab.
    let arch=new Path2D();arch.rect(-300,-300,1900,2120);
    arch.moveTo(cx+R,cy);arch.arc(cx,cy,R,0,TAU);
    for(const x of [46,1154]){
      arch.moveTo(x-66,632);arch.lineTo(x-66,155);arch.quadraticCurveTo(x-65,64,x,10);
      arch.quadraticCurveTo(x+65,64,x+66,155);arch.lineTo(x+66,632);arch.closePath()
    }
    g.fillStyle=gradient(g,0,-155,0,1230,P.ink,P.iron,P.ink,P.ebony);g.fill(arch,'evenodd');
    // Outer bands and spokes silhouetted against the atmospheric aperture.
    ring(g,cx,cy,R+28,P.ink,26);
    ring(g,cx,cy,R+23,P.slate,3.5);ring(g,cx,cy,R+36,P.iron,2.7);
    ring(g,cx,cy,R+9,P.verdigris,2);
    ring(g,cx,cy,R-4,P.ink,12);
    ring(g,cx,cy,R-13,P.flow,2.5);ring(g,cx,cy,R-18,P.ebony,4.4);
    ring(g,cx,cy,R-66,P.ink,8);ring(g,cx,cy,R-76,P.iron,1.8);
    for(let i=0;i<120;i++){
      const a=i*TAU/120;
      at(g,cx,cy,a,()=>{
        if(i%2===0){
          if(i%10===0){
            paint(g,'M 379 -14 L 421 -15 L 436 -19 L 437 19 L 422 14 L 379 15 L 360 0 Z',P.ink);
            diamond(g,407,0,22,7,P.verdigris);
            diamond(g,407,0,16,3,P.glass);
            dot(g,379,0,4,P.pollen);
            poly(g,[[370,-1],[350,0],[370,1]],P.ink)
          }else{
            poly(g,[[428,-4],[395,-2],[390,0],[395,2],[428,4]],P.ebony)
          }
          dot(g,459,0,i%10===0?4.3:1.65,i%10===0?P.flow:P.slate)
        }else dot(g,410,0,1.6,P.iron);
        if((i+5)%10===0){
          dot(g,480,0,9,P.ink,P.slate,2);dot(g,480,0,3,P.verdigris)
        }
      })
    }
    // Bell openings, tall narrow iron uprights, tracery.
    for(const side of [-1,1]){
      local(g,600,0,0,side,1,()=>{
        const lip='M 478 668 L 478 152 Q 480 57 554 -4 Q 630 54 630 154 L 630 676';
        paint(g,lip,null,P.ink,14);paint(g,lip,null,P.slate,2.5);
        paint(g,'M 489 638 L 489 164 Q 492 79 554 24 Q 612 78 619 164 L 619 655',null,P.iron,4);
        line(g,489,107,618,107,P.ink,9);
        poly(g,[[489,107],[495,90],[539,107],[554,72],[568,107],[609,90],[619,107]],P.ebony);
        ring(g,554,73,19,P.ink,6);
        for(let i=0;i<4;i++)dot(g,554+cos(i*PI*.5)*8,73+sin(i*PI*.5)*8,6,P.ebony);
        line(g,490,483,627,483,P.ink,14);line(g,490,476,627,476,P.slate,3);
        for(const y of [494,511,607,623])line(g,467,y,652,y,P.ink,6);
        for(let i=0;i<6;i++){
          const x=497+21*i;
          line(g,x,505,x,624,P.ebony,5);diamond(g,x,554,8,31,P.ink)
        }
        // Vertical cuts on the stone, widening into a tiered base.
        for(const x of [446,457,470]){
          line(g,x,442,x,928,P.ink,x===457?8:4);
          line(g,x+3,486,x+3,928,P.slate,2)
        }
        for(let i=0;i<4;i++){
          const x=293+34*i;
          paint(g,'M'+x+' 951 L'+x+' 686 Q'+(x+27)+' 581 463 523 L468 982',i%2?P.iron:P.ebony,P.ink,6)
        }
      })
    }
    const rng=rand('spandrel');
    for(let i=0;i<1280;i++){
      const x=rng()*1360-80,y=rng()*1220;
      if(hypot(x-cx,y-cy)<R+20||(abs(x-cx)>495&&y<645))continue;
      const h=.5+pow(rng(),3)*28;
      oval(g,x,y,.36+rng()*.62,h,alpha(P.flow,rng()*.23),.01*sin(x))
    }
  }
  function bell(g,x,y,k,side,a,P){
    local(g,x,y,a,k,k,()=>{
      line(g,0,-10,0,60,P.ink,8);dot(g,0,46,12,P.ink);
      at(g,0,51,-a*1.67,()=>{
        line(g,0,0,0,126,P.ink,6);dot(g,0,126,11,P.ink);dot(g,-2,129,5,P.ochre)
      });
      paint(g,'M -60 166 L -55 154 Q -37 142 -34 97 Q -30 65 -12 59 L -11 51 L 11 51 L 12 59 Q 30 65 34 97 Q 37 142 55 154 L 60 166 Q 0 176 -60 166Z',P.ink);
      paint(g,'M -45 149 Q -31 131 -29 95 Q -25 69 -9 67 Q -20 78 -19 99 Q -18 138 -31 147Z',P.slate);
      paint(g,'M -43 151 Q 0 155 43 151 L 47 154 Q 0 160 -48 154Z',P.flow);
      paint(g,'M -29 94 Q -25 77 -14 70 Q -25 80 -29 112Z',P.glass);
      paint(g,'M 13 70 Q 28 74 30 108 Q 25 86 13 70',P.verdigris);
      dot(g,0,8,10,P.slate,P.ink,4);dot(g,0,8,3.6,P.pollen);
      diamond(g,4,116,7,18,P.slate);
      dot(g,4,116,3,P.pollen)
    })
  }
  function hands(g,P,t,angle){
    const [x,y]=face;
    function hand(a,len,k){
      local(g,x,y,a,k,k,()=>{
        const l=len/k;
        poly(g,[[-76,0],[-44,-11],[-12,-7],[l*.64,-5],[l*.72,-14],[l*.87,-8],[l,0],[l*.87,8],[l*.72,14],[l*.64,5],[-12,7],[-44,11]],P.ink,P.ebony,2);
        poly(g,[[24,-2],[l*.66,-2],[l*.82,0],[l*.5,1.4],[24,1.4]],P.verdigris);
        dot(g,l*.72,0,16,P.ink);dot(g,l*.72,0,9,P.glass);dot(g,l*.72,0,4,P.ochre);
        diamond(g,l*.88,0,l*.09,3,P.paper);diamond(g,-45,0,16,5,P.flow)
      })
    }
    hand(-2.619+.003*angle,250,1.23);hand(-.655+.03*angle,350,.91);
    at(g,x,y,-1.78+t*TAU/60,()=>{
      line(g,-76,0,367,0,P.ink,3);diamond(g,342,0,29,5,P.ink);
      line(g,54,0,320,0,P.pollen,1.5);dot(g,-65,0,9,P.ink);dot(g,-65,0,4.5,P.pollen)
    });
    dot(g,x,y,29,P.ink,P.slate,3);dot(g,x,y,22,P.iron,P.flow,2);
    dot(g,x,y,12,P.ochre,P.ink,3);dot(g,x-1,y-1,7,P.pollen);dot(g,x-3,y-4,2.5,P.paper)
  }

  // The escapement. All wheels use the same pitch at the contacts, one
  // crest at phase zero. The holes in the body really reveal the plate.
  function rim(n,R){
    const p=new Path2D(),m=2*R/n,q=TAU/n;
    for(let i=0;i<n;i++)for(const [w,d] of [[-.5,-1.22],[-.34,-1.22],[-.286,-.90],[-.228,.36],[-.153,1],[.153,1],[.228,.36],[.286,-.90],[.34,-1.22]]){
      const a=q*(i+w),r=R+m*d;
      if(!i&&w===-.5)p.moveTo(...radial(r,a));else p.lineTo(...radial(r,a))
    }
    p.closePath();return p
  }
  function wheelplate(P,R,n,spokes,primary,k){
    const margin=46,D=(R+margin)*2,outer=rim(n,R);
    const m=2*R/n,root=R-1.22*m,inner=R*.705;
    const shape=new Path2D(outer);
    // Petalled, arched subtraction with tapering roots.
    for(let i=0;i<spokes;i++){
      let mid=(i+.5)*TAU/spokes,da=PI/spokes;
      const pt=(r,a)=>radial(r*R,mid+da*a);
      shape.moveTo(...pt(.315,0));
      shape.bezierCurveTo(...pt(.33,-.38),...pt(.52,-.76),...pt(.63,-.74));
      shape.quadraticCurveTo(...pt(.687,-.75),...pt(.692,-.48));
      shape.arc(0,0,.692*R,mid-da*.48,mid+da*.48);
      shape.quadraticCurveTo(...pt(.687,.75),...pt(.63,.74));
      shape.bezierCurveTo(...pt(.52,.76),...pt(.33,.38),...pt(.315,0));shape.closePath()
    }
    const b=C.surface(k*D,k*D,s=>{
      s.scale(k,k);s.translate(D*.5,D*.5);
      s.lineJoin='miter';s.lineWidth=4;s.strokeStyle=P.ink;s.stroke(shape);
      s.fillStyle=gradient(s,-R*.61,-R,R*.4,R,primary?P.flow:P.slate,primary?P.verdigris:P.iron,primary?P.slate:P.ebony);
      s.fill(shape,'evenodd');
      let rng=rand('chasing'+n);
      s.save();s.clip(shape,'evenodd');
      ring(s,0,0,inner+2,P.ink,5.5);ring(s,0,0,inner+5,P.glass,1.4);
      ring(s,0,0,root-3,P.ink,3);ring(s,0,0,root-6,primary?P.glass:P.verdigris,1.2);
      for(let i=0;i<spokes;i++){
        local(s,0,0,TAU*i/spokes,R/174,R/174,()=>{
          paint(s,'M 28 0 L 73 -14 Q 98 -10 122 -15 L 119 0 Q 90 -9 44 3 Z',P.iron);
          paint(s,'M 50 7 Q 92 1 121 9 Q 102 7 66 13 Z',primary?P.glass:P.verdigris);
          paint(s,'M 49 -1 Q 75 -11 109 0 Q 78 10 49 -1 Z',P.ink);
          paint(s,'M 55 -1 Q 74 -7 99 0 Q 75 4 55 -1Z',primary?P.flow:P.slate);
          dot(s,86,-.3,2,P.ink);
          dot(s,116,0,7.5,P.ink);dot(s,116,0,4.3,primary?P.glass:P.flow);
          dot(s,116,0,2,P.iron);
          rot(s,PI/spokes,()=>paint(s,'M54 0 L86 18 L84 -20Z',P.iron))
        })
      }
      for(let i=0;i<n;i++){
        const a=i*TAU/n;
        at(s,0,0,a,()=>{
          const lineY=m*.59,tip=R+m;
          poly(s,[[root-1,-m],[tip-1,-lineY*.72],[tip-1,lineY*.72],[root+2,m],[root+2,.31*m],[tip-5,0],[root+2,-.27*m]],primary?P.slate:P.iron);
          poly(s,[[root,-.81*m],[tip-1,-.47*m],[tip-1,.35*m],[tip-3,.10*m],[tip-4,-.22*m]],primary?P.vapour:P.flow);
          poly(s,[[root,.85*m],[tip-1,.38*m],[R+5,.22*m]],P.ink);
          for(let j=0;j<3;j++)line(s,root+5+j*3,.3*m,root+2+j*3,.52*m,P.ink,.85);
          if(i%3===0&&primary){
            diamond(s,(inner+root)*.5,0,8,14,P.ink);
            dot(s,(inner+root)*.5,0,4,P.flow);
            dot(s,(inner+root)*.5,0,1.6,P.paper)
          }else{
            let r=(inner+root)*.5;
            arc(s,0,0,r,-.08,.08,P.ink,primary?4.5:3.2);
            arc(s,0,0,r-3,-.089,.019,primary?P.vapour:P.flow,.9)
          }
          for(let j=0;j<3;j++){
            const a0=(.287+j*.095)*TAU/n;
            line(s,...radial(inner+8,a0),...radial(root-7,a0+.019),P.ink,.9)
          }
        })
      }
      for(let i=0;i<4600;i++){
        const a=TAU*rng(),r=(R+2*m)*sqrt(rng());
        oval(s,...radial(r,a),rng()*.7+.17,.43+pow(rng(),4)*2.4,i%3?alpha(P.ink,.28):alpha(P.paper,.39),a+rng()*.32)
      }
      for(let i=0;i<90;i++){
        let r=.27*R+rng()*.73*R;
        sweep(s,0,0,r,TAU*rng(),rng()*.21,.4+rng(),i%3?alpha(P.ink,.56):alpha(P.vapour,.72))
      }
      s.restore();
      ring(s,0,0,R*.267,P.ink,8);ring(s,0,0,R*.259,primary?P.paper:P.flow,1.4);
      dot(s,0,0,R*.235,P.ink,P.verdigris,3);
      for(let i=0;i<12;i++)dot(s,...radial(.206*R,TAU*i/12),i%3?.85:2.3,primary?P.vapour:P.flow)
    });
    return {b,D,shape}
  }
  function wheel(g,f,x,y,R,n,spokes,a,main=false){
    const P=f.P,k=main?2.8:1.9;
    const {b,D,shape}=f.memo('wheel'+n+'p'+R,()=>wheelplate(P,R,n,spokes,main,k));
    at(g,x,y,0,()=>{
      at(g,1,15,a,()=>{g.fillStyle=alpha(P.ink,.83);g.fill(shape,'evenodd')});
      for(let i=8;i>=2;i-=3)at(g,-i*.4,i,a,()=>{
        g.fillStyle=i===8?P.ink:P.iron;g.fill(shape,'evenodd');
        paint(g,shape,null,i===8?P.ink:P.ebony,2.5)
      });
      rot(g,a,()=>g.drawImage(b,-D/2,-D/2,D,D));
      // A fixed light catches a different row of burrs as the slab turns.
      for(let i=0;i<n;i++){
        const ang=i*TAU/n+a,light=clamp(.24-.83*sin(ang+.54)),m=2*R/n;
        if(light>0)rot(g,ang,()=>{
          poly(g,[[R+m-1,-.46*m],[R+m-1,.46*m],[R+m*.78,.44*m],[R+m*.64,.31*m],[R+m*.65,-.21*m],[R,-.68*m]],alpha(main?P.paper:P.glass,light));
          line(g,R*.72,-4,R*.72,4,alpha(P.paper,light*.8),1.4)
        })
      }
      sweep(g,0,0,R*.753,-2.77,1.25,2.1,main?P.paper:P.flow);
      sweep(g,0,0,R*.838,.06,1.65,1.7,P.verdigris);
      sweep(g,0,0,R*.275,-2.84,1.5,2,main?P.paper:P.glass);
      hubcap(g,P,R*.19,a,main)
    })
  }
  function hubcap(g,P,r,a,main){
    dot(g,0,3,r,P.ink);dot(g,0,0,r,main?P.ochre:P.verdigris,P.ink,2.6);
    dot(g,-.035*r,-.08*r,.88*r,main?P.pollen:P.flow);
    sweep(g,0,0,r*.88,3.32,1.84,r*.14,main?P.paper:P.vapour);
    rot(g,a,()=>{
      const p=Array.from({length:8},(_,i)=>radial(r*.71,i*TAU/8));
      poly(g,p,P.ink);
      dot(g,0,0,r*.46,P.slate,P.verdigris,1.5);
      line(g,-r*.38,0,r*.38,0,P.ink,max(1.6,r*.12));
      line(g,-r*.26,-r*.064,r*.26,-r*.064,main?P.vapour:P.glass,.81);
      for(let i=0;i<4;i++)dot(g,...radial(r*.79,i*PI*.5+.16),r*.07,P.ink)
    })
  }
  function liveInk(g,f,t,a,V){
    // Chips cleave from the leading shoulder. The previous wheel phase
    // gives every free droplet a release point and tangential velocity.
    const P=f.P,n=24,R=pitch+module;
    f.signature(()=>{
      if(V<.001)return;
      at(g,...hub,0,()=>{
        for(let i=0;i<n;i++){
          const p=a+i*TAU/n;
          const k=.36+.64*pow(max(0,-sin(p)),.6),v=V*k;
          at(g,0,0,p,()=>{
            poly(g,[[R-v*.85,-7],[R+v*.22,-6],[R+v*.54,-1.6],[R+v*.14,6],[R-.8,7],[R-v*.48,3],[R-v*.15,-3]],P.paper);
            dot(g,R+.07*v,3.25,v*.86,P.paper);
            dot(g,R+v*.08,3.25,v*.66,P.pollen);
            dot(g,R-1.5,-5.3,v*.37,P.pollen);
            if(i%2===0)dot(g,R-5.5,7.2,v*.32,P.paper);
            const swell=v*(.72+.28*cos(p*5+i*9));
            const y=-1.6+2.8*cos(i*145.81);
            dot(g,R+v*1.27,y,swell*.52,P.pollen);
            dot(g,R+v*2.23,y-1.8,swell*.22,P.paper);
            // The foam cuts a branching white aperture along the flank.
            poly(g,[[R-2,5],[R-5,v+1.6],[R-v*2.7,8.2],[R-v*1.75,5.65]],P.paper);
            poly(g,[[R-6,-6.2],[R-v*2.8,-7.9],[R-v*3,-9.4]],P.pollen)
          })
        }
        for(let j=0;j<64;j++){
          const seed=rand('splash'+j);
          const life=.32+.52*seed(),dt=(t+life*seed())%life;
          const phase=theta(t-dt)+TAU*floor(seed()*24)/24;
          if(sin(phase)>.25)continue;
          const w=omega(t-dt),weight=clamp(.35-.83*sin(phase))*ease(.02,.27,abs(w)),u=dt/life;
          const h=4+dt*(44+seed()*88),v=R*w*dt*(.51+.41*seed());
          const x=(R+h)*cos(phase)-v*sin(phase),y=(R+h)*sin(phase)+v*cos(phase)+77*dt*dt;
          const r=V*pow(seed(),1.6)*.85*weight*pow(max(0,sin(u*PI)),.64);
          if(r<.2)continue;
          if(j%5===0)star(g,x,y,r*2,P.paper,phase);
          else{
            oval(g,x,y,r,r*(1.15+w*.38),j%4?P.pollen:P.paper,phase);
            if(r>2)dot(g,x-.27*r,y-.44*r,r*.28,P.paper)
          }
        }
      })
    })
  }
  function casing(g,P,angle){
    at(g,600,1118,0,()=>{
      g.fillStyle=P.ebony;g.fillRect(-765,137,1530,654);
      for(const s of [-1,1]){
        local(g,0,0,0,s,1,()=>{
          paint(g,'M 32 175 Q 195 162 204 38 L235 50 Q 206 151 254 194 L-10 244 Z',P.iron,P.ink,7);
          paint(g,'M 20 189 Q 164 175 198 89 Q 182 156 134 169 L192 166 Q 153 192 20 189 Z',P.slate);
          for(let j=0;j<4;j++)line(g,108+16*j,186,108+16*j,217,P.ink,6);
          for(let j=0;j<7;j++){
            const b=.29+.18*j;
            dot(g,...radial(187,b),4.8,P.ink);dot(g,...radial(187,b),2.5,P.flow)
          }
        })
      }
      arc(g,0,0,161,.3,2.84,P.ink,17);
      arc(g,0,0,163,.37,2.78,P.verdigris,2.5);
      arc(g,0,0,169,.28,2.86,P.ink,4);
      for(let i=0;i<20;i++)rot(g,PI*(i+.5)/20,()=>{
        diamond(g,163,0,3,9,i%4===0?P.flow:P.slate);
        diamond(g,175,0,7,2,P.ink)
      })
    })
  }
  function train(g,f,t,a,V){
    const P=f.P, r=pitch+smallR;
    for(let side of [-1,1]){
      const b=side<0?PI-.069:.069,x=hub[0]+r*cos(b),y=hub[1]+r*sin(b);
      const phase=b+PI-(PI-24*(b-a))/17;
      wheel(g,f,x,y,smallR,17,5,phase);
      // Dark outboard carriers turn on a deeper plane.
      const q=side<0?PI-.158:.158;
      const rr=module*15/2;
      wheel(g,f,x+cos(q)*(rr+smallR),y+sin(q)*(rr+smallR),rr,15,5,q+PI-(PI-17*(q-phase))/15)
    }
    wash(g,hub[0],hub[1]-74,297,P.flow,.12+.14*ease(6.8,9.68,t));
    wheel(g,f,...hub,pitch,24,8,a,true);
    liveInk(g,f,t,a,V)
  }

  // The stems are paired lifting rods. Each elbow is a circle intersection
  // of two arms of the same, fixed length, even during the spring recoil.
  function pose(t,cam){
    const [x0,y0,xt,yt,R,start,bloom,dur,lean,pitch,id]=cam;
    const dir=lean>0?1:-1, bx=x0,by=y0+73;
    const rise=byPhase(t,start,bloom+.41);
    const settle=max(0,t-bloom-.21);
    const wob=sin(settle*9.2)*exp(-settle*2.2);
    const u=byPhase(t,bloom,bloom+dur);
    const after=ease(bloom,bloom+dur,t);
    const x=mix(bx-dir*(id===1||id===2?184:151),xt,rise)+dir*((id===4?0:id===0||id===3?-6:-83)*sin(PI*rise)-wob*10)
      +after*(sin(2.39*t+id)*2.2+.6*sin(4*t+id));
    const y=mix(by+309,yt,rise)-wob*15+after*sin(t*2+id)*1.5;
    const len=hypot(bx-xt,by-yt)*.548;
    const dx=x-bx,dy=y-by,d=hypot(dx,dy),alt=sqrt(max(0,len*len-.25*d*d));
    const elbow=[(bx+x)*.5+dir*dy/d*alt,(by+y)*.5-dir*dx/d*alt];
    const angle=lean*(.42+.58*rise)+dir*((id===1||id===2?-.23:.244)*sin(rise*PI)-.091*wob)+.021*after*sin(t*2.44+id);
    const tilt=.185+(pitch-.185)*(.11*rise+.89*u)+.025*wob;
    return {x,y,R,id,dir,bloom,dur,rise,open:u,angle,tilt,base:[bx,by],elbow,len}
  }
  function rivet(g,P,x,y,r){
    dot(g,x,y,r*1.17,P.ink);
    dot(g,x,y,r,P.verdigris);dot(g,x,y+1,r*.78,P.ebony);
    sweep(g,x,y,.86*r,-2.91,2.15,r*.14,P.glass);
    dot(g,x,y,.39*r,P.ochre);dot(g,x-r*.06,y-r*.12,r*.26,P.pollen)
  }
  function leaf(g,P,x,y,a,L,w,side,spread,bright){
    local(g,x,y,a,L/100,w/24*side,()=>{
      const h=.3+.7*spread;g.scale(1,h);
      // Hooked split steel leaves. Cuts are repeated at the same fractions
      // along a curved central rib and their lengths depend on the margin.
      const p=paint(g,'M0 0 C15 -8 15 -19 38 -24 L35 -21 Q51 -29 68 -25 L62 -23 Q85 -25 104 -20 Q86 -17 75 -6 L79 -7 Q68 4 52 6 L58 7 Q28 11 0 0Z',
        gradient(g,0,8,4,-26,P.ebony,P.slate,bright?P.flow:P.verdigris),P.ink,3);
      clip(g,p,()=>{
        paint(g,'M1 0 Q41 -10 112 -22 L100 14 H0Z',P.ink);
        for(let i=1;i<9;i++){
          const u=i/10,X=u*94,y0=-18*u-1.25,h=19*sin(PI*pow(u,.87));
          poly(g,[[X,y0],[X+14,y0-h*.87],[X+17,y0-h*.9],[X+6,y0]],P.ink);
          poly(g,[[X+3,y0+1],[X+22,y0+h*.72],[X+15,y0+h*.72]],bright?P.verdigris:P.slate)
        }
        paint(g,'M1 0 Q56 -15 104 -20 Q51 -11 0 2Z',bright?P.glass:P.flow);
        line(g,16,-3,28,-6,P.paper,.91)
      });
      paint(g,'M 15 -14 Q42 -31 76 -25 Q41 -25 15 -14',bright?P.vapour:P.flow);
      dot(g,8,-2,3.65,P.ink);dot(g,8,-2,1.6,P.pollen)
    })
  }
  function rod(g,P,A,B,k,dir,u,top,id){
    const d=hypot(B[0]-A[0],B[1]-A[1]),phi=atan2(B[1]-A[1],B[0]-A[0]);
    at(g,A[0],A[1],phi,()=>{
      const curve=q=>[q*d,dir*k*10*sin(PI*q)];
      for(const [w,c] of [[25,P.ink],[17,P.slate],[12,P.ebony],[5,P.verdigris],[2,P.glass]]){
        ribbon(g,curve,q=>(w+(w>8?10:0)*(1-sin(q*PI)))*k,c)
      }
      let off=dir*24*k;
      line(g,0,0,d,0,P.ink,6*k);line(g,0,0,d,0,P.flow,1.3*k);
      mark(g,[[d*.06,0],[d*.16,off],[d*.82,off],[d*.94,0]],P.ink,8*k);
      line(g,d*.16,off,d*.82,off,P.verdigris,3.2*k);
      line(g,d*.30,off-1,d*.73,off-1,P.vapour,.85*k);
      for(let j of [.16,.81]){
        let [px,py]=curve(j);
        line(g,px,py,px,off,P.ink,7*k);
        rivet(g,P,px,off,k*5.3)
      }
      if(top){
        for(let j=0;j<3;j++){
          const s=j%2?-dir:dir;
          const [px,py]=curve(.18+j*.246);
          const a=s*(.09+(.63+.175*j)*u);
          leaf(g,P,px,py,a,120*k*(1+.17*sin(j*2+id)),25*k,s,u,j!==1)
        }
      }else{
        const [px,py]=curve(.63);
        leaf(g,P,px,py,dir*(.1+.8*u),121*k,34*k,dir,u,false)
      }
    })
  }
  function stem(g,P,o,t) {
    if(o.rise<.0001)return;
    const k=o.id===4?1.23:.94,leafOpen=byPhase(t,o.bloom-.47,o.bloom+.64);
    rod(g,P,o.base,o.elbow,k,o.dir,leafOpen,false,o.id);
    rod(g,P,o.elbow,[o.x,o.y],k,o.dir,leafOpen,true,o.id);
    rivet(g,P,...o.elbow,19*k);
    // As each latch opens, a line of yellow slips along the lifting rod.
    const contact=byPhase(t,o.bloom-.54,o.bloom+.31);
    if(contact>0&&contact<1){
      const [x,y]=o.elbow;const dx=o.x-x,dy=o.y-y;
      for(let j=0;j<6;j++){
        const h=clamp(contact-.041*j),r=sin(PI*h)*(.93-.108*j);
        if(r>0)dot(g,x+dx*h,y+dy*h,4.7*r,P.pollen);
      }
      star(g,x+dx*contact,y+dy*contact,9*sin(PI*contact),P.paper,.19)
    }
    at(g,o.x,o.y,o.angle,()=>{
      const L=o.R*.55;
      for(let side of [-1,1]){
        leaf(g,P,0,10,-PI*.5+side*(.37+1.54*leafOpen),L*1.15,L*.27,side,leafOpen,true)
      }
      poly(g,[[-L*.44,-5],[L*.44,-5],[L*.24,L*.37],[0,L*.56],[-L*.24,L*.37]],P.iron,P.ink,4.2);
      rivet(g,P,0,L*.26,L*.19)
    })
  }

  // Arc-length parametrisation of a curved leaf-spring. Each blade makes a
  // rotation about its own tangential pin. A rolled margin gives the paper
  // an actual fold in the transverse direction. Cuts, pins, veins and
  // changing facets use this same surface, not a texture of a whole flower.
  const counts=[
    [6,8,6,5], [7,8,7,6], [7,9,8,5], [6,6,6,6], [8,10,9,7]
  ];
  function blade(o,t,tier,i){
    const {R,id,tilt,bloom,dur}=o, N=counts[id][tier],tag=i*74.7+id*23+tier*113.2;
    const phase=TAU*(i+.24+(tier%2)*.5)/N+.031*sin(tag*2.3);
    const delay=[0,.063,.155,.267][tier]+.033*(1+cos(phase+1.3))+.024*sin(tag);
    const start=bloom+delay*dur,stop=bloom+dur*([.64,.76,.88,1][tier]+.04*cos(phase));
    const u=byPhase(t,start,stop);
    const coast=max(0,t-stop+.055);
    const spring=.052*sin(10.7*coast)*exp(-3.9*coast);
    const twist=((tier%2===0?.92:-1.14)*u-.51)*.182;
    const phi=phase+twist+.034*sin(t*1.81+tag)*u;
    const cp=cos(phi),sp=sin(phi),ct=cos(tilt),st=sin(tilt);
    const length=[.954,1,.814,.622][tier]*(1+.044*sin(tag+.67));
    const L=R*length;
    const A=[2.21,1.586,1.174,.924][tier]+(.086*sin(tag+.2))+(id===2?.046:0);
    const beta=[.47,.68,.76,.64][tier]+.073*cos(tag*2.81);
    const open=mix(-.093,A,u)+spring+.014*u*sin(tag+t*2.17);
    const a0=beta+open,b2=beta*2,k=1/b2;
    const base=[.107,.091,.076,.052][tier];
    const width=[.087,.276,.268,.22][tier]*(8.25/N)*[.79,1.17,.93,1.01,1.10][id];
    const lean=.12*sin(tag*.91)+[.08,.035,.10,.08,-.025][id];
    const shape1=[.84,.471,.72,.61,.47][id]+(tier===0?.175:0);
    const cos0=cos(a0),sin0=sin(a0);
    const face=st*sin(open)-sp*ct*cos(open);
    const lit=clamp(.58+.19*cp-.23*sp+.07*sin(tag*2.05));
    function uv(s,q){
      const ps=a0-b2*s,ca=cos(ps),sa=sin(ps);
      const pe=pow(max(0,sin(PI*pow(s,1.24))),shape1);
      const ripple=1+.021*sin(s*42+tag)+.022*sin(s*15+tag*3.82);
      const wh=width*(.054*(1-s)+pe*ripple);
      const fold=wh*(.28*q*q+.077*q+.026*abs(q))*min(1,1.6*s);
      const axial=(sin0-sa)*k+fold*sa,radial=(ca-cos0)*k+(base/length)-fold*ca;
      const lateral=(q*wh+lean*s*s*(1-.47*s)*u);
      const y=radial*sp+lateral*cp;
      return [(radial*cp-lateral*sp)*L,(st*y-ct*axial)*L]
    }
    return {L,uv,phase,phi,front:sin(phase)>0,u,face,lit,tag,tier,i,id,sp,cp,st,ct}
  }
  function metalPetal(g,f,b){
    const P=f.P,{L,uv,phase,u,face,lit,tag,tier,i,id,sp,cp}=b;
    const exposed=ease(-.19,.49,face)*(.27+.73*u),bright=exposed*(.77+.23*lit);
    const sep=tier===0,inner=tier===3;
    const base=tint(P.ebony,P.slate,bright*.84);
    const middle=tint(sep?P.iron:P.slate,sep?P.verdigris:tier===1?P.flow:P.glass,bright);
    const upper=tint(sep?P.slate:P.verdigris,sep?P.flow:tier===1?P.glass:P.vapour,bright);
    const flash=tint(P.flow,sep?P.glass:P.paper,exposed);
    const outline=max(1.8,L*.018);
    const coords=(s,e,side,n)=>{
      let path=[];
      for(let j=0;j<=n;j++)path.push(uv(mix(s,e,j/n),side));
      return path
    };
    // The tooth cuts are made in the side, before projection. No two
    // tiers share their cusp positions, so the crown keeps a live contour.
    const side=s=>{
      const r=[];
      for(let j=0;j<=27;j++){
        const h=j/27;
        if((j===21||j===24||(j===18&&id%2===0))&&tier!==3){
          r.push(uv(h-.018,s*.986),uv(h-.006,s*(sep?.78:.845)))
        }
        r.push(uv(h,s))
      }
      return r
    };
    const l=side(-1),r=side(1),shape=new Path2D();
    shape.moveTo(...l[0]);
    for(const p of l.slice(1))shape.lineTo(...p);
    for(let j=r.length-2;j>=0;j--)shape.lineTo(...r[j]);
    shape.closePath();
    const root=uv(.07,0),tip=uv(.97,0);
    const faces=gradient(g,...root,...tip,[0,base],[.37,middle],[.77,upper],[1,tint(upper,flash,.52)]);
    g.save();g.translate(-.4,L*.018);
    paint(g,shape,P.ink,P.ink,outline*1.12);g.restore();
    paint(g,shape,faces,P.ink,outline);
    const jaw=(s0,s1,q0,q1,bow,color,div=8)=>{
      const p=[],r=[];
      for(let j=0;j<=div;j++){
        const a=j/div,s=mix(s0,s1,a),q=mix(q0,q1,a),d=sin(PI*a)*bow;
        p.push(uv(s,q+d));r.push(uv(s,q-d*.24))
      }
      poly(g,p.concat(r.reverse()),color)
    };
    // Softly split the two differently rolled halves with dark ink.
    clip(g,shape,()=>{
      const sideDark=cp>.19?1:-1;
      poly(g,coords(0,1,sideDark,18).concat(coords(1,0,0,18)),alpha(P.ink,.19+.19*(1-exposed)));
      jaw(.019,.993,.04,.036,.109,tint(P.ink,P.slate,exposed*.69),14);
      jaw(.11,.97,-.02,-.03,-.073,flash,12);
      jaw(.24,.94,.093,.20,.266,alpha(P.ink,.72),12);
      jaw(.31,.871,.12,.215,.14,upper,12);
      if(!sep){
        for(let d of [-1,1]){
          let start=.117+.026*sin(tag);
          jaw(start,.806,d*.62,d*.83,d*.35,P.ink);
          jaw(start+.11,.765,d*.655,d*.816,d*.17,middle);
          for(let j=0;j<5;j++){
            let s=.26+j*.099+.014*cos(j*4+tag),end=s+.165+.074*sin(PI*s);
            const q1=.174+.086*sin(tag+6*s);
            jaw(s,end,d*q1,d*(.7+.14*sin(s*PI)),d*(j%2?.11:.146),j%2?base:P.ink);
            if(j>1)jaw(s+.022,end+.026,d*(q1+.009),d*.89,d*.03,flash)
          }
          // Erased knife slots on the ends of the steel plates.
          for(let j=0;j<4;j++){
            let start=.73+.045*j+.019*sin(tag+j);
            jaw(start,min(1,start+.086),d*(.32+.1*j),d*.91,d*.05,alpha(P.ink,.62))
          }
        }
      }else{
        jaw(.11,.91,-.22,-.53,-.59,P.ink,10);
        jaw(.198,.816,-.33,-.55,-.22,P.verdigris,10)
      }
      // The moving print edge becomes visible as the inside turns upwards.
      f.signature(()=>{
        const c=flash;
        for(let d of [-1,1]){
          const start=.16+.41*(1-exposed)+.095*sin(tag+d);
          poly(g,coords(start,.999,d*.98,15).concat(coords(.999,start,d*(.964-.138*exposed),15)),c);
          if(!sep){
            poly(g,coords(.59,.986,d*.81,14).concat(coords(.986,.59,d*.77,14)),c);
            for(let j=0;j<4;j++){
              const a=.77+j*.042;
              jaw(a,min(a+.09,.995),d*.17,d*.62,d*.054,c)
            }
          }
        }
        if(!sep)jaw(.50,.996,.015,-.055,-.079,c,14)
      });
      const knot=uv(.32,0),r0=L*(.021+.012*abs(face));
      dot(g,...knot,r0*1.56,P.ink);
      dot(g,...knot,r0,tint(P.verdigris,(i+tier)%2?P.pollen:P.glass,u));
      dot(g,knot[0]-.18*r0,knot[1]-.24*r0,.38*r0,P.vapour);
      for(let j=0;j<3;j++)dot(g,...uv(.417+.073*j,-.084),max(.44,.0068*L),j===2?P.paper:P.ink)
    })
  }
  // A raised escapement forms the heart; separate sprung filaments carry
  // two rows of little gilded metal anthers.
  function heart(g,P,o,t){
    const {R,id,bloom,dur,tilt}=o,sp=sin(tilt),cp=cos(tilt);
    const u=byPhase(t,bloom+dur*.28,bloom+dur*.86);
    const a=theta(t)-theta(bloom);
    const y=-R*(.265+.102*u)*cp;
    const n=id===4?23:16,k=R*(.183+.052*u);
    at(g,0,y,0,()=>{
      for(let j=0;j<n;j++){
        const ang=j*TAU/n+.22*a,lit=.5+.5*cos(ang*4.3+id);
        const e=byPhase(t,bloom+dur*(.32+.15*lit),bloom+dur*(.78+.14*lit));
        const s=sin(ang),c=cos(ang);
        const z=R*(.155+(.124+.158*lit)*e);
        const up=R*(.016+.14*e+.015*sin(t*5+ang*3))*cp;
        const X=c*z,Y=s*z*sp-up;
        const w=R*(.020+.017*lit)*(.46+.54*u);
        mark(g,[[c*k*.35,s*k*.35*sp],[X*.67,Y*.74-.026*R],[X,Y]],P.ink,w*.84);
        line(g,X*.67,Y*.74-.026*R,X,Y,P.pollen,w*.37);
        oval(g,X,Y,w*1.05,w*.76,P.pollen,ang,P.ink,max(1.4,R*.009));
        dot(g,X-w*.26,Y-w*.28,.27*w,P.paper)
      }
      local(g,0,0,0,1,max(.25,sp),()=>{
        rot(g,-.62*a,()=>{
          const r=rim(13,k);
          paint(g,r,P.pollen,P.ink,R*.018);
          for(let j=0;j<13;j++){
            dot(g,...radial(k*.76,TAU*j/13),R*.011,P.ink)
          }
        });
        dot(g,0,0,k*.66,P.slate,P.ink,R*.018);dot(g,0,0,k*.55,P.flow);
        hubcap(g,P,k*.448,a,true)
      })
    })
  }
  function flower(g,f,t,o){
    if(o.rise<.00001)return;
    const P=f.P;
    at(g,o.x,o.y,o.angle,()=>{
      const back=[],front=[];
      for(let j=0;j<4;j++){
        const row=Array.from({length:counts[o.id][j]},(_,i)=>blade(o,t,j,i));
        row.sort((a,b)=>sin(a.phase)-sin(b.phase));
        back.push(...row.filter(b=>!b.front));
        front.push(...row.filter(b=>b.front))
      }
      for(const b of back)metalPetal(g,f,b);
      for(const b of front.filter(b=>b.tier===0))metalPetal(g,f,b);
      heart(g,P,o,t);
      for(const b of front.filter(b=>b.tier>0).sort((a,b)=>b.tier-a.tier))metalPetal(g,f,b);
      // The lift pin carries the central gear through the iris. As the
      // front plates clear, its lower half is no longer hidden behind them.
      const raised=byPhase(t,o.bloom+.58*o.dur,o.bloom+.91*o.dur);
      if(raised>0){
        let iris=new Path2D(),R=o.R;
        iris.ellipse(0,-R*.367*cos(o.tilt),R*.462*raised,R*.461*raised*sin(o.tilt),0,0,TAU);
        clip(g,iris,()=>heart(g,P,o,t))
      }
    })
  }

  function release(g,P,t,o){
    if(t<o.bloom+.39*o.dur)return;
    const seed=rand('filaments'+o.id);
    for(let j=0;j<(o.id===4?118:45);j++){
      const d=o.bloom+(.48+.53*seed())*o.dur;
      const life=1.04+1.37*seed(),dt=t-d;
      const a=TAU*seed(),k=.44+seed(),r=seed(),drag=1.13;
      if(dt<=0||dt>life)continue;
      const body=pose(d,cams[o.id]);
      const X=body.x+.24*body.R*sin(body.angle),Y=body.y-.3*body.R*cos(body.angle);
      const z=(1-exp(-dt*drag))/drag*o.R;
      const x=X+cos(a)*z*k*1.84-9*dt*dt,y=Y+(sin(a)*k*1.47-1.33)*z+dt*dt*41;
      const v=pow(max(0,sin(dt/life*PI)),.75)*(.75+4*r)*(o.id===4?1.27:1);
      if(j%5===1)star(g,x,y,v*2.15,P.paper,.14);
      else dot(g,x,y,v,j%4?P.pollen:P.paper)
    }
  }
  function chain(g,P,x,y,len,r,slant){
    at(g,x,y,slant,()=>{
      for(let j=0;j<len;j++){
        const y=j*2.65*r;
        oval(g,0,y,r,1.71*r,null,0,P.ink,r*.66);
        line(g,-r,y-.61*r,-r,y+.42*r,P.slate,r*.23);
        line(g,0,y+r,0,y+r*1.81,P.ink,r*.92);
        line(g,-r*.2,y+r*1.08,-r*.2,y+r*1.58,P.verdigris,r*.19)
      }
    })
  }
  function scene(g,f){
    const {P,t}=f,angle=theta(t),V=f.bind(clamp(abs(omega(t))/1.52)),c=camera(t);
    const buds=cams.map(d=>pose(t,d));
    g.fillStyle=P.ink;g.fillRect(0,0,1200,1200);
    function plate(label,fn,parallax,k=1.62){
      const w=1550,h=1850,x=-175,y=-175;
      const img=f.memo(label,()=>C.surface(w*k,h*k,s=>{
        s.scale(k,k);s.translate(-x,-y);fn(s,P)
      }));
      plane(g,c,parallax,()=>g.drawImage(img,x,y,w,h))
    }
    plate('sky',sky,.45,1.22);
    plane(g,c,.45,()=>{
      const light=ease(1.5,9.8,t);
      stain(g,353+light*219,373,401+light*145,326,-.32,P.vapour,.14+light*.22);
      stain(g,850,287,353,244,-.12,P.glass,.24*light);
      // A small field of drifting flecks behind the inked dial.
      const rnd=rand(848);
      for(let j=0;j<66;j++){
        const px=105+rnd()*950,py=rnd()*550,k=rnd();
        const rad=(1.5+k*4)*(.5+.45*sin(t*2.4+k*66));
        star(g,px-5*t*k,py-4*t,rnd()*.6+rad,P.vapour,.11)
      }
    });
    plate('tower',tower,.71);
    plane(g,c,.71,()=>{
      at(g,...face,.174*sin(PI*t+.73),()=>{
        line(g,0,15,0,984,P.ink,15);line(g,-3,15,-3,984,P.verdigris,3);
        dot(g,0,904,75,P.iron,P.ink,9);
        dot(g,0,904,63,P.slate,P.ink,6);
        ring(g,0,904,50,P.flow,3)
      });
      hands(g,P,t,angle);
      for(const side of [-1,1]){
        const onset=max(0,t-(side<0?1.98:4.3));
        const swing=.29*sin(5.1*onset)*exp(-.59*onset)*side;
        bell(g,600+side*541,110,.84,side,swing,P)
      }
    });
    plane(g,c,.81,()=>{
      for(const side of [-1,1]){
        chain(g,P,600+side*448,587,40,6.6,.013*cos(3*t));
        chain(g,P,600+side*397,632,40,4.2,.026*sin(3*t));
        const sx=600+side*412;
        g.save();g.globalAlpha=.52;
        wheel(g,f,sx,1118,193,32,8,-side*angle*.23);
        wheel(g,f,600+side*199,1219,226,38,9,side*angle*.19);g.restore()
      }
      // Reservoir casing masks the levers while they are folded.
      casing(g,P,angle)
    });
    plane(g,c,.928,()=>{
      for(const o of buds){
        const a=byPhase(t,o.bloom-.45,o.bloom+.2),b=byPhase(t,o.bloom+.2,o.bloom+o.dur);
        if(a>0)stain(g,o.x,o.y-o.R*.36,o.R*1.51,o.R*1.76,o.angle,P.flow,(.26-.19*b)*a)
      }
      for(const o of buds)stem(g,P,o,t);
      for(const i of [1,2,0,3,4])flower(g,f,t,buds[i]);
      for(const o of buds)release(g,P,t,o)
    });
    plane(g,c,1,()=>{
      train(g,f,t,angle,V)
    });
    plane(g,c,1.21,()=>{
      for(const side of [-1,1]){
        chain(g,P,600+side*628,-18,66,9,.008*cos(2*t+side));
        wheel(g,f,600+side*465,1251,202,29,7,-angle*.5)
      }
    });
    const grainPlate=f.memo('cotton',()=>grain(1200,1200,22,'cotton'));
    g.drawImage(grainPlate,0,0,1200,1200)
  }
  return scene
})();
function draw(g,f){BLOOM(g,f)}
