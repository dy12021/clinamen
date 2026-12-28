// 日轮下的遗城 — a two-plate woodcut, 300 independent exposures.
// Coordinate units are pixels in the 1200-square print. No external images or fonts.
function draw(g,f) {
  const {ink:K,pitch:Z,umber:B,rust:R,ochre:O,gold:G,pale:Y,paper:W,sun:S}=f.P;
  const {mix:M,clamp:L,ease:E,alpha:A,tint:T,rand,TAU}=C;
  const {sin,cos,exp,pow,sqrt,abs,min,max,floor,PI,atan2}=Math;
  const time=f.t;
  g.imageSmoothingQuality='high';
  const sq=x=>x*x, bell=(x,m,d)=>exp(-sq((x-m)/d)), pulse=(x,a,b,c,d)=>E(a,b,x)*(1-E(c,d,x));
  const n2=(a,b)=>Math.hypot(a,b)||1;
  // The forward dolly continues after the wind drops.
  const travel=t=>.20*L(t/10)+.8*E(.65,9.7,t);
  const drift=travel(time);
  function view(t,d=1) {
    const e=1-travel(t);
    return [600+188*d*e,600+(185*d-60)*e,1-.212*d*e];
  }
  function project(t,d,x,y) {
    const [u,v,k]=view(t,d);return [u+(x-600)*k,v+(y-600)*k]
  }
  const rect=(x,y,w,h,c)=>{g.fillStyle=c;g.fillRect(x,y,w,h)};
  const ln=(x,y,a,b,c,w=1)=>C.line(g,x,y,a,b,c,w);
  const poly=(p,c,s=null,w=1,end=true)=>C.poly(g,p,c,s,w,end);
  const stroke=(p,c,w=1)=>poly(p,null,c,w,false);
  const path=(p,c,s,w)=>C.paint(g,p,c,s,w);
  const disc=(x,y,r,c,s=null,w=1)=>C.oval(g,x,y,r,r,c,0,s,w);
  const grad=(x,y,X,Y,...stops)=>C.gradient(g,x,y,X,Y,...stops);
  const place=(x,y,a,s1,s2,fn)=>C.local(g,x,y,a,s1,s2,fn);
  const clip=(shape,fn)=>C.clip(g,shape,fn);
  const sequence=(n,fn)=>Array.from({length:n},(_,i)=>fn(i,i/(n-1)));
  const reverse=x=>x.slice().reverse();
  function opacity(op,fn) {
    if(op<.001)return;g.save();g.globalAlpha*=L(op);fn();g.restore();
  }
  function plate(name,x,y,w,h,k,fn) {
    const img=f.memo('plate:'+name,()=>C.surface(w*k,h*k,ctx=>{
      const prior=g;g=ctx;g.scale(k,k);g.translate(-x,-y);fn();g=prior;
    }));
    g.drawImage(img,x,y,w,h);
  }
  function world(d,fn) {
    const [x,y,s]=view(time,d);place(x,y,0,s,s,()=>{g.translate(-600,-600);fn()})
  }
  // Offset a sampled spine along its actual normal, then close the cut with a
  // tapered return stroke. Its centreline can have any orientation, even curls.
  function incise(p,w,c) {
    let q=[],r=[];
    for(let i=0,n=p.length;i<n;i++) {
      const [x,y]=p[i],[a,b]=p[max(0,i-1)],[u,v]=p[min(i+1,n-1)];
      const h=(typeof w==='number'?w:w(i/(n-1),i,x,y))*.5/n2(u-a,v-b);
      q.push([x+(v-b)*h,y-(u-a)*h]);r.push([x-(v-b)*h,y+(u-a)*h]);
    }
    return poly(q.concat(r.reverse()),c)
  }
  function cut(a,b,fn,w,c,n=42,tip=.62) {
    return incise(sequence(n,(i,t)=>fn(M(a,b,t))),t=>w*pow(max(0,sin(PI*t)),tip),c)
  }
  function star(x,y,r,c) {
    poly([[x,y-r],[x+r*.13,y-r*.19],[x+r*.73,y],[x+r*.13,y+r*.15],[x,y+1.45*r],[x-r*.12,y+r*.19],[x-r*.73,y],[x-r*.13,y-r*.17]],c);
  }
  // Radial sky and the horizontal hatch plate share a fixed solar centre.
  function sky() {
    let rng=rand(7801);
    const tone=g.createRadialGradient(0,80,135,0,110,795);
    for(const [at,col] of [[0,Y],[.17,G],[.33,O],[.55,R],[.73,B],[1,K]])tone.addColorStop(at,col);
    rect(-990,-590,1980,1420,tone);
    rect(-990,-590,1980,1420,grad(0,-352,0,410,[0,A(K,.94)],[.21,A(B,.38)],[.55,A(R,.04)],[.81,A(G,.57)],[1,A(Y,.97)]));
    for(let i=0;i<420;i++){
      const a=(i+rng())*TAU/420,r=212+rng()*46,Ri=r+40+430*pow(rng(),1.7),w=.001+rng()*.007;
      const v=(a,r)=>[cos(a)*r,sin(a)*r];
      poly([v(a-w,r),v(a+w,r),v(a,Ri)],A(rng()<.58?Y:K,.05+rng()*.11))
    }
    for(let i=0;i<130;i++){
      const y=-360+i*5.8;
      for(let side of [-1,1]) {
        let x=side*(110+260*rng());
        cut(x,side*1010,u=>[u,y+2.4*sin(u*.006+i*.09)],.65+1.6*rng(),A(y>0?R:K,.22),26)
      }
    }
    for(let i=0;i<1600;i++) {
      const x=rng()*1680-840,y=-460+rng()*614;
      if(x*x+y*y<222*222)continue;
      const size=.28+rng()**5*1.23;
      if(i%61===0)star(x,y,2.6+4.1*rng(),W);
      else rect(x,y,size,size,A(rng()<.5?Y:W,.18+rng()*.78));
    }
    for(const r of [210,214,222,239,242,296])disc(0,0,r,null,A(r===210?W:Y,r>230?.44:.83),r===210?2.5:1);
    for(let i=0;i<216;i++){
      const a=i*TAU/216,len=(i%9===0?36:i%3===0?15:6);
      ln(cos(a)*224,sin(a)*224,cos(a)*(224+len),sin(a)*(224+len),A(Y,.72),i%9===0?2:.92);
    }
    for(let i=0;i<17;i++) {
      const a=rng()*TAU;
      g.beginPath();g.arc(0,0,250+rng()*40,a,a+.06+rng()*.8);
      g.strokeStyle=A(Y,.62);g.lineWidth=.52+rng()*.8;g.stroke();
    }
    disc(0,0,202,grad(0,-198,0,214,S,S,W,Y));
    for(let i=0;i<21;i++){
      const y=80+i*5.6,b=sqrt(202**2-y*y);
      ln(-b,y,b,y,A(O,.28),.52+i*.092)
    }
  }
  function cirrus(x,y,len,depth,seed,light) {
    const rng=rand(seed);
    place(x,y,-.037,1,1,()=>{
      for(let j=0;j<14;j++) {
        let q=rng(),a=-(.1+rng()*.23)*len, b=(.22+.93*rng())*len;
        const h=depth*(.025+pow(rng(),3)*.20), rise=rng()*depth*.33;
        cut(a,b,u=>[u,q*depth-rise*bell(u,.13*len,.28*len)+4*sin(.01*u+q)],h,
          A(j%5===0?R:light,.29+.45*rng()),38,1.4)
      }
    });
  }
  function backdrop() {
    const scale=.853+.147*drift;
    const x=700-74*drift,y=254+58*drift;
    place(x,y,0,scale,scale,()=>plate('sky',-1040,-580,2080,1290,1.1,sky));
    const d=36*time+29*drift;
    cirrus(-185+d*.43,170+54*drift,393,33,17,O);
    cirrus(1058+d*.25-90*drift,98+36*drift,480,25,188,Y);
    cirrus(881+d*.38-194*drift,292+75*drift,370,36,9,Y);
    cirrus(-188+d*.5-125*drift,405+39*drift,755,39,379,Y);
    cirrus(332+d*.3-110*drift,365+69*drift,322,10,34,W);
    world(.48,()=>plate('land',-650,318,2750,620,1.12,mesas));
  }
  function mesas(){
    for(let m=0;m<3;m++){
      let r=rand(341+m);
      const ground=x=>565+m*54+33*sin(.006*x+m)+12*sin(.017*x+m)+54*bell(x,630,340);
      let base=[];
      for(let x=-700;x<2200;) {
        let y=ground(x),h=(22+114*r()**1.9),w=h*(.17+.92*r());
        base.push([x,y],[x+.21*w,y-h*.27],[x+.35*w,y-h*.28],[x+.48*w,y-h*.85],
          [x+.50*w,y-h],[x+.75*w,y-h*(.93+.1*r())],[x+.78*w,y-h*.73],[x+.86*w,y-h*.71],
          [x+w,y-h*.11],[x+1.35*w,y+5]);x+=w*(1.23+r()*.9);
      }
      let col=[T(O,G,.49),T(O,R,.22),T(B,R,.79)][m];
      let shape=poly([...base,[2240,940],[-700,940]],grad(0,442+m*61,0,664+m*36,col,T(O,Y,.5)));
      clip(shape,()=>{
        for(let j=0;j<260;j++) {
          let x=-655+r()*2800,y=440+r()*300;
          cut(x,x+40+310*r(),u=>[u,y+2*sin(u*.023)],1+r()*7,A(r()<.58?Y:B,.16),12)
        }
      });
      stroke(base,A(Y,.7),1);
    }
  }

  // Masonry. Lit ends face the sun. Course joints and voids sit in stone-local
  // coordinates, so the projected streets remain still as the sand retreats.
  function arch(x,y,w,h,c,b=null,lw=1,kind=0) {
    const p=new Path2D(),r=w*.5,hp=min(h*.76,r*(kind?1:1.58));
    p.moveTo(x-r,y+h);p.lineTo(x-r,y+hp);
    if(kind)p.bezierCurveTo(x-r,y-hp*.338,x+r,y-hp*.338,x+r,y+hp);
    else{
      p.bezierCurveTo(x-r,y+hp*.49,x-r*.51,y+hp*.23,x,y);
      p.bezierCurveTo(x+r*.51,y+hp*.23,x+r,y+hp*.49,x+r,y+hp)
    }
    p.lineTo(x+r,y+h);p.closePath();return path(p,c,b,lw)
  }
  function ovalRing(x,y,w,h,c,edge=null,lw=1) {return C.oval(g,x,y,w/2,h/2,c,0,edge,lw)}
  function ledge(x,y,w,h,light=G,dark=K) {
    rect(x-w*.5,y,w,h,dark);
    rect(x-w*.51,y,w*1.02,h*.3,light);
    rect(x-w*.5,y+h*.64,w*.86,max(.7,h*.1),O);
    rect(x-w*.47,y+h*.33,w*.64,h*.12,light);
    rect(x-w*.5,y,w*.04,h*.8,W)
  }
  function motif(x,y,w,h,n,c=G,base=K) {
    const pitch=w/n;
    rect(x-w/2,y,w,h,base);
    for(let i=0;i<n;i++){
      let xx=x-w/2+pitch*i;
      poly([[xx+.06*pitch,y+h*.15],[xx+.48*pitch,y+h*.84],[xx+.94*pitch,y+h*.15],[xx+.48*pitch,y+h*.45]],c)
    }
    ln(x-w*.5,y,x+w*.5,y,c,.93);ln(x-w*.5,y+h,x+w*.5,y+h,c,.86);
  }
  function blocks(x,y,w,h,seed,lit,shadow,step=9) {
    const r=rand(seed);rect(x,y,w,h,lit);
    for(let y0=y+step*.6;y0<y+h;y0+=step){
      const dx=r()*step*2.8;
      ln(x,y0,x+w,y0,A(shadow,.37),.57+r()*.85);
      for(let xx=x+dx;xx<x+w;xx+=step*(1.58+1.86*r())){
        ln(xx,y0,xx,min(y0+step,y+h),A(shadow,.36),.47+r()*.65);
        if(r()<.31)rect(xx,y0+.67,min(w+x-xx,step*1.67),min(y+h-y0-.67,step*.77),A(r()<.4?Y:shadow,.08+r()*.23));
      }
    }
    for(let j=0;j<w*h/225;j++){
      let xx=x+r()*w, yy=y+r()*h;
      rect(xx,yy,.41+r()**2*6,.49+r()*.91,A(r()<.62?shadow:W,.2+r()*.48))
    }
  }
  function crown(x,y,w,h,n,seed,c=K) {
    let r=rand(seed),pitch=w/n;
    for(let i=0;i<n;i++){
      if(r()<.14)continue;
      const xc=x-w/2+i*pitch,top=y-(.49+.59*r())*h;
      const cutout=.48+.24*r();
      poly([[xc,y+1],[xc,top+h*.3],[xc+pitch*.1,top],[xc+pitch*cutout,top+.44*h*r()],[xc+pitch*cutout,y+1]],c);
      ln(xc+.06*pitch,top,xc+pitch*cutout,top+h*.12,Y,.96);
      rect(xc,top+h*.28,pitch*.076,y-top-h*.25,G);
    }
  }
  function wall(x,y,w,h,seed,lit=O,side=K,steps=10,bite=.33) {
    const rng=rand(seed);
    blocks(x-w/2,y,w,h,seed,lit,side,steps);
    const a=x+w/2-w*bite;
    poly([[a,y],[x+w/2,y],[x+w/2,y+h],[a-w*.08,y+h],[a,y+h*.47],[a-w*.06,y+h*.46]],side);
    for(let i=0;i<h/steps;i++) {
      const b=y+steps*(i+.64);ln(a-6-rng()**2*w*.45,b,x+w*.49,b,side,.6+steps*.17*rng());
      ln(a+2,b-1,x+w*.42,b-1,A(lit,.56),.55+rng()*.58)
    }
    rect(x-w*.5,y,1.8,h*.93,Y);
    ledge(x,y-2,w+4,steps*.84,lit===G?Y:G,side);
  }
  function house(x,y,w,h,seed,dist) {
    const rng=rand(seed), unit=max(2.8,w*.13),side=dist?T(B,R,.24):K;
    const lit=(dist?[R,O,T(R,O,.43)]:[R,G,O,T(R,O,.4),T(O,G,.46)])[floor(rng()*(dist?3:5))];
    const n=max(1,floor(w/(unit*1.72)));
    rect(x,y,w,h,lit);
    const a=x+w*(.23+rng()*.43);
    rect(a,y,x+w-a,h,side);
    rect(x,y,w,1.34,Y);rect(x-1,y+1.33,w+2,unit*.45,side);
    for(let i=0;i<h/(unit*.85);i++){
      const by=y+unit*(i+.69)*.85;
      ln(x+w*.2*rng(),by,x+w,by,A(side,.48),.82);
      ln(a,by,x+w*.95,by,A(lit,.43),.6)
    }
    for(let i=0;i<n;i++){
      const u=x+(i+.52)*w/n;
      if(rng()>.18)arch(u,y+unit*.91,unit*.81,unit*1.72,u<a?side:Z);
      if(rng()>.4)rect(u-unit*.35,y+unit*3.6,unit*.53,unit*.88,Z);
    }
    if(rng()<.26){
      arch(x+w*.45,y-w*.32,w*.66,w*.33,side,Y,.64,1);
      rect(x+w*.1,y,w*.76,1.67,lit);
    }else if(rng()<.43)crown(x+w*.5,y,w,unit*.69,5,seed,side)
    if(rng()<.27)rect(x+w*.77,y-unit*1.66,w*.1,unit*1.66,side);
  }
  function district(y,seed,s,dist=0) {
    const rng=rand(seed);
    for(let x=-365;x<1690;) {
      let w=(15+rng()**1.4*57)*s,h=w*(.44+rng()*1.31);
      const floorY=y+sin(x*.013+seed)*23+sin(x*.029)*12+rng()*27;
      house(x,floorY-h*.78,w,h+143,seed*100+x,dist);x+=w*(.64+.54*rng());
    }
  }
  // Fluted shafts with lotus capitals. A missing upper edge is chipped
  // individually rather than hidden behind the adjacent building.
  function column(x,y,w,h,chipped=false) {
    const lo=y+h;
    const top=chipped?[[x-.39*w,y-.25*w],[x-.28*w,y-.33*w],[x-.2*w,y-.05*w],
      [x+.14*w,y+.07*w],[x+.19*w,y+.24*w],[x+.4*w,y+.14*w]]:
      [[x-.37*w,y],[x+.37*w,y]];
    const body=poly([...top,[x+.5*w,lo],[x-.5*w,lo]],K);
    clip(body,()=>{
      rect(x-w,y-w,w*.89,h+w,O);rect(x-w*.5,y-w,w*.21,h+w,G);
      for(let i=0;i<8;i++){
        let u=(i+.44)/8-.5;
        ln(x+u*w*.68,y-w,x+u*w,lo,i===0?W:i<=3?K:B,w*.047)
      }
      for(let i=1;i<h/w;i++){
        let yy=y+i*w;ln(x-.5*w,yy,x+.5*w,yy+1,K,w*.055);
        ln(x-.5*w,yy+2,x,yy+3,Y,w*.026)
      }
    });
    stroke(top,Y,max(1,w*.07));
    if(!chipped) {
      poly([[x-w*.74,y-w*.45],[x+w*.74,y-w*.45],[x+w*.39,y+w*.51],[x-w*.4,y+w*.51]],K);
      for(let i=-3;i<=3;i++) {
        const a=i*w*.17;
        poly([[x+a,y-w*.32],[x+a+w*.12,y-.29*w],[x+a*.57,y+w*.37]],i<0?Y:O);
      }
      ledge(x,y-.59*w,1.53*w,w*.26,Y);
      ledge(x,y+.41*w,w*.98,w*.23,G);
    }
    ledge(x,lo-w*.41,w*1.21,w*.24,G);ledge(x,lo-w*.17,w*1.48,w*.35,G);
  }
  function pin(x,y,r,h) {
    poly([[x-r,y],[x-r*.32,y-h*.71],[x,y-h],[x+r*.28,y-h*.7],[x+r,y]],Z);
    ln(x-r*.41,y-h*.35,x-r,y,Y,max(.7,r*.26));
    for(let i=0;i<3;i++){
      const cy=y-h*(.09+.17*i),R0=r*(1.66-i*.37);
      disc(x,cy,R0,K,G,max(.68,r*.32));disc(x-R0*.4,cy-R0*.3,R0*.31,Y);
    }
  }
  // Ribbed sandstone vault. Rib spacing compresses in silhouette. Bands have
  // varying arc depth, tracked by local height so they stay in the same courses.
  function vault(x,y,r,h,seed,main=false) {
    const rng=rand(seed);
    const shape=u=>r*pow(sin(PI*pow(u,1.32)*.838),.67);
    const flank=(q,u)=>[x+shape(u)*q,y-h*(1-u)+r*.047*(1-q*q)*u];
    const body=poly(sequence(55,(i,u)=>flank(-1,u)).concat(sequence(55,(i,u)=>flank(1,1-u))),K,Z,1.5);
    clip(body,()=>{
      for(let j=0;j<17;j++){
        const q0=sin((j/17-.5)*PI),q1=sin(((j+1)/17-.5)*PI);
        const p=sequence(40,(i,u)=>flank(q0,u)).concat(sequence(40,(i,u)=>flank(q1,1-u)));
        const col=[W,Y,G,Y,G,G,O,R,B,K,K,Z,Z,K,B,K,R][j];
        poly(p,col);stroke(sequence(30,(i,u)=>flank(q0,u)),j<9?K:O,j<9?r*.011:r*.007)
      }
      for(let j=0;j<26;j++){
        const u=(j+.3)/26;
        let a=-.9+rng()*.94;
        cut(a,1,q=>flank(q,u),r*(.01+.036*u),Z,20);
        if(j%2===0)cut(-1,a+.14,q=>flank(q,u+.008),r*.012,W,18)
      }
      if(main)f.signature(()=>{
        for(let j=0;j<14;j++){
          const u=.16+j*.057;
          const a=-1+.18*sin(j*.74);
          cut(a,.9,v=>flank(v,u),width*(.24+.68*u),K,29,.88);
          cut(-.99,-.18,v=>flank(v,u+.012),.44+width*.09,W,14);
        }
      });
      for(let i=0;i<r*2;i++){
        const u=.16+.81*rng(),q=rng()*2-1,[a,b]=flank(q,u);
        rect(a,b,.32+rng()*1.8,.7,q<0?K:G)
      }
    });
    stroke(sequence(38,(i,u)=>flank(-1,u)),W,max(.8,r*.021));
    pin(x,y-h+3,r*.043,r*.63);
    const wp=shape(1)*2;
    ovalRing(x,y,wp*1.09,.188*r,K,G,r*.023);
    ledge(x,y-.07*r,wp*1.14,.179*r,Y);
  }
  function watch(x,y,w,h,seed,type=0) {
    const H=y+h,R0=w*.5,rng=rand(seed),taper=w*.22;
    const pts=[[x-R0-taper,H],[x-R0,y],[x+R0,y],[x+R0+taper,H]];
    let body=poly(pts,K);
    clip(body,()=>{
      rect(x-R0-taper,y,w*.7,h,G);rect(x-w*.23,y,w*.19,h,O);
      rect(x-w*.04,y,w*.12,h,R);rect(x+w*.38,y,w*.04,h,R);
      for(let i=0;i< h/(w*.113);i++){
        let yy=y+w*(.09+i*.113);
        let n=(yy-y)/h;
        ln(x-R0-taper*n,yy,x+w,yy+.04*w,K,(.014+.037*rng())*w);
        ln(x-w*.46,yy+2,x-w*.05,yy+3,Y,w*.019);
        ln(x+.16*w,yy+.11*w,x+w*.45,yy+.1*w,O,w*.019);
      }
      for(let j=0;j<5;j++) {
        let a=x+(-.39+.19*j)*w;
        arch(a,y+w*.41,.11*w,.66*w,K);
        if(j!==4)arch(a,y+w*1.66,.11*w,.39*w,Z);
        if(j>1)rect(a-.036*w,y+w*.47,.018*w,.58*w,R)
      }
      for(let p=0;p<9;p++){
        const xx=x+(-.47+.115*p)*w;
        ln(xx,y+w*2.38,xx+(xx-x)*.39,H,p<4?B:R,w*.024)
      }
    });
    stroke(pts.slice(0,2),Y,1.6);
    ledge(x,y+w*1.25,w*1.25,.15*w,Y);
    motif(x,y+w*2.21,w*1.13,.19*w,9,G);
    ledge(x,y+w*2.40,w*1.21,.11*w,Y);
    if(type===2) {
      crown(x,y,w*1.05,.37*w,5,seed);ledge(x,y,w*1.14,w*.12);
      return
    }
    ledge(x,y,w*1.28,w*.24,Y);
    rect(x-w*.37,y-w*.62,w*.74,w*.63,K);
    for(let i=0;i<4;i++) {
      const X=x+w*(-.36+.22*i);
      rect(X,y-.59*w,w*.05,w*.58,i===0?W:G);
      arch(X+w*.095,y-.49*w,w*.14,w*.32,Z,O,w*.016);
    }
    ledge(x,y-.68*w,.94*w,w*.14);
    if(type===1) {
      poly([[x-w*.41,y-w*.68],[x,y-w*1.58],[x+w*.41,y-w*.68]],K);
      poly([[x-w*.41,y-w*.68],[x,y-w*1.58],[x-w*.13,y-w*.68]],G);
      pin(x,y-w*1.5,w*.03,w*.44)
    } else vault(x,y-.69*w,w*.48,w*.55,seed)
  }

  function arcade(x,y,count,pitch,h,broken=false) {
    const r=rand(x+y+pitch);
    // Compound path punches real apertures into the wall.
    rect(x-pitch*.18,y+h-5,pitch*(count+.31),180,K);
    ledge(x+pitch*count*.5,y+h-8,pitch*(count+.34),11,G);
    for(let j=0;j<count;j++){
      const X=x+j*pitch, yy=y+sin(j*.83)*2;
      if(broken&&(j===1||j===count-2)) {
        let offset=pitch*(.8+.87*r());column(X+pitch*.05,yy+offset,pitch*.35,h-offset,true);
        continue;
      }
      const a=X+pitch*.5,wide=pitch*.66;
      let p=new Path2D();
      p.moveTo(X,yy+h);p.lineTo(X,yy);p.lineTo(X+pitch+.6,yy);p.lineTo(X+pitch+.6,yy+h);
      p.lineTo(a+wide*.5,yy+h);p.lineTo(a+wide*.5,yy+pitch*.88);
      p.bezierCurveTo(a+wide*.5,yy+pitch*.19,a-wide*.5,yy+pitch*.19,a-wide*.5,yy+pitch*.88);
      p.lineTo(a-wide*.5,yy+h);p.closePath();path(p,K);
      clip(p,()=>{
        rect(X,yy,pitch*.16,h,O);
        rect(X+pitch*.834,yy,pitch*.06,h,R);
        for(let i=0;i<9;i++){
          let angle=PI*(1+i/8);
          const rr=pitch*.8;
          ln(a,yy+.88*pitch,a+rr*cos(angle),yy+.88*pitch+rr*sin(angle),O,pitch*.022)
        }
        motif(a,yy+pitch*.07,pitch,pitch*.107,9,G);
        for(let k=.27*pitch;k<h;k+=pitch*.12){
          ln(X,yy+k,X+pitch,yy+k,A(G,.53),.8)
        }
      });
      ledge(a,yy-pitch*.045,pitch*1.016,pitch*.13);
      column(X,yy+.89*pitch,pitch*.24,h-pitch*.89);
    }
  }
  function oldTown() {
    district(662,31,.84,1);
    for(const args of [
      [-63,516,33,229,123,1],[52,556,41,192,312,0],[148,523,36,275,330,2],
      [256,513,31,219,331,1],[321,458,26,262,332,0],[394,459,24,275,321,1],
      [839,451,25,288,314,1],[934,488,37,207,332,0],[1003,534,40,286,832,2],
      [1105,528,28,219,131,1],[1271,465,35,236,993,0]
    ])watch(...args);
    for(const [x,y,r] of [[93,560,57],[276,554,62],[405,520,56],[815,528,61],[945,567,49],[1173,570,68]]) {
      wall(x,y,r*1.48,r*2.1,x,G,K,8,.63);
      vault(x,y,r,r*.99,x);
    }
    arcade(-122,584,9,46,136,true);arcade(835,555,11,46,179,true);
    district(713,914,1.13,1);
    rect(-475,404,2300,470,grad(0,416,0,825,A(G,.06),A(O,.47)));
  }
  function citadel() {
    for(const a of [[365,495,50,270,805,1],[830,469,54,295,663,0]])watch(...a);
    for(const [x,y,r] of [[442,504,54],[759,493,49]]) {
      wall(x,y,r*1.4,160,x,O,K,7,.6);
      vault(x,y,r,r*1.04,x)
    }
    for(const [x,y,w] of [[511,406,32],[689,405,31]])watch(x,y,w,163,x,1);
    wall(600,383,174,176,148,G,K,8,.46);
    // Drum below the great dome. Columns and their high slit windows
    // project in successive narrow, bright and dark planes.
    const drum=168;
    rect(516,338,drum,96,K);ledge(600,338,176,11,Y);
    for(let i=0;i<13;i++) {
      let u=(i+.5)/13,x=600+sin(PI*(u-.5))*81;
      let w=.69+sin(PI*u)*14.7;
      const c=i<5?G:i<7?O:R;
      arch(x,355,w*.7,36,Z,c,1.08);
      rect(x-w*.41,354,w*.107,42,i<4?Y:c);
      rect(x-.81,370,1.4,13,c);
    }
    motif(600,392,172,10,21);
    ledge(600,402,190,11,Y);
    wall(600,418,218,124,44,O,K,8,.49);
    for(let i=-3;i<=3;i++){
      let x=600+i*29;
      arch(x,431,22,62,K,G,1);
      arch(x,438,14,54,Z,B,2);rect(x-5,454,1.8,33,O);
      column(x-14.5,438,8,62);
    }
    ledge(600,497,245,17,Y);
    for(const [x,y,w] of [[467,384,43],[733,387,43]])watch(x,y,w,229,x,0);
    for(let i=0;i<6;i++){
      let w=362+i*41;
      wall(600,512+i*23,w,64,901+i,i%2?O:R,K,8,.55);
      for(let j=-1;j<=1;j+=2){
        for(let k=0;k<i+2;k++){
          let a=600+j*(w/2-11-k*13);
          arch(a,522+i*23,5.3,12,Z);
          rect(a-3,527+i*23,1,6,G)
        }
      }
    }
    for(let [x,y,w] of [[279,582,56],[926,569,57],[179,565,51],[1101,580,51]]) {
      watch(x,y,w,226,x,x===179||x===926?2:1);
      if(x===179||x===926) {
        wall(x+7,y-w*.24,w*.77,87,x,O,K,7,.66);
        crown(x+7,y-w*.24,w*.77,13,4,x);
      }
    }
    district(742,71,1.25);
    district(793,59,1.3);
  }
  // The solar device over the entrance rhymes with the low white sun.
  function emblem(x,y,a) {
    place(x,y,0,a,a,()=>{
      for(let s of [-1,1])place(0,0,0,s,1,()=>{
        for(let j=0;j<6;j++){
          let xx=119-j*9;
          let h=-13+j*4;
          poly([[11,h+7],[xx*.76,h-4],[xx,h-3],[xx-7,h],[xx*.72,h],[10,h+11]],j%3===0?Y:G)
        }
        for(let j=0;j<12;j++){
          const a=20+j*7;
          ln(a,0,a+3,12-(j*.73),K,1.3)
        }
      });
      disc(0,0,19,Z,Y,1.7);disc(0,0,14,G);disc(0,0,10,R);disc(0,0,6,W);
      for(let j=0;j<16;j++){
        const a=j*PI/8;
        ln(7*cos(a),7*sin(a),13*cos(a),13*sin(a),Y,1.7)
      }
    })
  }
  function pylon(x,y,w,h,seed) {
    const r=rand(seed);
    const p=poly([[x-w*.61,y+h],[x-w*.44,y],[x+w*.44,y],[x+w*.61,y+h]],K);
    clip(p,()=>{
      blocks(x-w*.66,y,1.35*w,h,seed,O,K,11);
      poly([[x-w*.16,y],[x-w*.05,y+h],[x+.71*w,y+h],[x+.71*w,y]],K);
      for(let i=0;i<h/10;i++) {
        let yy=y+i*10;
        ln(x-w*.42,yy,x+w*.48,yy+1.9,K,1.4);
        ln(x+w*.31,yy+2,x+w*.44,yy+2.6,O,.8)
      }
      arch(x,y+w*.57,w*.48,h*.61,Z,G,w*.031);
      arch(x,y+w*.72,w*.31,h*.48,K,O,w*.023);
      rect(x-.13*w,y+1.1*w,.07*w,h*.44,R);
      for(let i=0;i<9;i++) {
        let yy=y+w*.98+i*8;
        rect(x-.08*w,yy,.18*w,.07*w,i%3?B:R)
      }
      motif(x,y+w*.21,w,.16*w,9,G);
      for(let k=0;k<34;k++) {
        const a=x+(r()-.5)*w,b=y+r()*h;
        rect(a,b,.75+r()*3.5,.84,r()<.5?W:G)
      }
    });
    ledge(x,y-.07*w,w*1.04,.18*w,Y);
    crown(x,y-.07*w,w*.98,.12*w,7,seed);
    ln(x-w*.44,y,x-w*.61,y+h,Y,2.2)
  }
  function portal() {
    // Outer precinct and the passage under the gate.
    wall(600,539,348,256,483,G,K,11,.45);
    rect(470,551,260,225,K);
    rect(483,556,234,209,R);
    blocks(490,552,220,211,73,O,K,12);
    poly([[500,551],[709,551],[709,784],[614,784],[646,661]],K);
    for(let i=0;i<7;i++){
      const w=215-i*10.8,y=557+i*4.8;
      arch(600,y,w,201-i*4.8,[K,G,Z,R,G,K,Z][i]);
    }
    // Splayed joints in the wedge-shaped arch stones.
    for(let side of [-1,1]){
      for(let j=0;j<15;j++){
        let u=(j+.5)/15;
        const pt=k=>{
          let w=107-k*24;
          return [600+side*w*sin(u*1.56),559+k*22+(124-k*19)*(1-cos(u*1.51)+.054*u)];
        };
        const [a,b]=pt(0),[X,Y]=pt(1);
        ln(a,b,X,Y,K,1.4)
      }
    }
    const tunnel=arch(600,589,146,168,Z);
    clip(tunnel,()=>{
      for(let side of [-1,1]) {
        for(let j=0;j<5;j++){
          let x=600+side*(70-j*8),y=624+j*9;
          rect(x,y,side*4,160,j===0?R:B);
          ln(x,y+34,x+side*6,y+27,j<2?G:R,1.5)
        }
      }
      arch(595,651,50,101,K,B,2);
      arch(595,681,24,72,Z,R,1);
      // A narrow sliver of light reaches the ground at the other end.
      poly([[590,706],[592,695],[595,745],[630,757],[552,757],[590,743]],O);
      poly([[590,704],[592,723],[592,745],[576,751],[590,742]],Y);
      for(let j=0;j<5;j++)ln(566,738+j*3,625,738+j*3,Z,1.6)
    });
    for(let side of [-1,1]) {
      for(let i=0;i<3;i++){
        let x=600+side*(107+i*21);
        column(x,592+i*3,16-i,183-i*3,i===2&&side<0)
      }
      pylon(600+side*171,535+(side>0?11:0),68,257,side+64);
    }
    ledge(600,504,303,15,Y);
    rect(462,517,276,34,K);
    motif(600,515,278,7,36,O);
    emblem(600,538,1.03);
    rect(493,762,214,26,K);
    for(let j=0;j<4;j++)ledge(600,750+j*6,162+j*12,6,j===0?W:G);
    for(let side of [-1,1]){
      const x=600+side*173;
      const s=side<0?0:11;
      wall(x,490+s,48,45,61,G,K,6,.45);
      crown(x,489+s,47,10,4,x);
      for(let i=0;i<3;i++)arch(x-15+i*14,503+s,7,18,Z);
    }
  }
  function processionalWay() {
    const rng=rand(897);
    poly([[428,776],[772,776],[1011,1062],[189,1062]],K);
    for(let j=0;j<27;j++) {
      const u=j/27, y=774+213*u+120*u*u,w=211+257*u+129*u*u;
      const h=6+7*u;
      rect(600-w/2,y,w,h+4,K);
      rect(600-w/2,y,w,h*.28,O);
      rect(600-w/2,y,w*(.43+.11*sin(j*.74)),h*.36,G);
      rect(600-w*.39,y,w*.18*rng(),h*.19,Y);
      rect(600-w*.07,y,w*(.14+.39*u),h*.7,K);
      for(let i=0;i<6;i++)rect(600+w*(rng()-.5),y,w*.025*rng(),h*.34,K);
      for(let s of [-1,1]) {
        const x=600+w*.5*s;
        poly([[x,y],[x+s*(37+u*19),y],[x+s*(45+u*19),y+h+7],[x,y+h+7]],s<0?O:B);
        rect(x,y,s*(34+u*22),h*.27,s<0?Y:G);
        ln(x,y,x+s*8,y+h+9,K,3)
      }
    }
    for(let side of [-1,1]){
      pylon(600+side*145,747,43,79,side);
      pylon(600+side*208,797,58,130,side*2);
    }
  }
  function metropolis() {
    world(.74,()=>plate('old-town',-400,306,2030,694,1.25,oldTown));
    world(.96,()=>{
      plate('citadel',-390,269,2020,769,1.35,citadel);
      vault(600,342,102,114,709,true);
    });
    world(1.03,()=>{
      plate('portal',-90,449,1420,680,1.45,()=>{
        for(let d=0;d<2;d++){
          const x=d?831:4;arcade(x,d?672:678,6,66,164,true)
        }
        for(let [x,y,w] of [[57,662,54],[310,642,68],[880,668,61],[1060,641,57]])pylon(x,y,w,187,x);
        portal();processionalWay();silt()
      })
    });
  }

  // Sand transport. Each crest has its own phase velocity and decay. Height
  // is evaluated at the place and time a grain is shed, including in stills.
  function sandState(t) {
    const dol=travel(t), p=473+106*E(-1,2,t)+347*E(1.32,4.9,t)+236*E(4,7.6,t);
    const rise=124*pulse(t,.05,2.58,2.6,5.21)+52*pulse(t,5.21,5.89,6.1,7.9);
    return {t,dol,p,rise,wind:.18+.82*pulse(t,.18,2.44,4.21,6.38)+.31*pulse(t,5.42,6.12,6.64,8.25)}
  }
  function settling(t) {return t<7?t:7+.84*(1-exp(-(t-7)/.84))+.08*(t-7)}
  function profile(s,q,x,noLift=false) {
    const {p,dol,rise}=s, t=settling(s.t);
    const ripple=2.7*sin(x*.022-t*1.38)+1.2*sin(x*.042-t*2.11);
    if(q===0){
      let erode=E(0,2.85,t-2.52-.00163*x-.119*sin(x*.012-.85*t));
      const dx=x-p;
      const ridge=583-238*exp(-sq(dx/466))-47*exp(-sq((dx-252)/379))
        +16*sin(.008*dx-.8*t)+7*sin(.014*dx-1.75*t);
      const after=843+142*bell(x,580,274)+26*sin(x*.009-t*.66)+10*sin(x*.02-t*1.27);
      return M(ridge,after,erode)+ripple*(.4+.6*erode)
        -(noLift?0:rise*bell(x,p,253)*(1-erode));
    }
    if(q===1) {
      let p1=1104+81*sin(1.41*t)-196*dol;
      let base=786+122*sin(.0048*x-1.4-.5*t)+41*sin(.008*x-.7*t);
      let after=964+98*bell(x,531,349)-57*bell(x,1202,170)+18*sin(.008*x-.88*t);
      return M(base,after,E(3.3,7.85,t))-(118*bell(x,p1,280)+30*bell(x,40+60*t,250))*pulse(t,.9,2,3.15,6)+ripple;
    }
    if(q===2) {
      const xx=x+298*dol;
      let start=957-208*bell(xx,119+90*sin(.83*t),414)+45*sin(xx*.007-.76*t);
      let after=1037+104*bell(x,470,246)+54*sin(x*.007-.38*t);
      return M(start,after,E(2,7.3,t))-108*bell(x,205+245*(t-3.64),251)*pulse(t,3,4.83,5.21,7.62)+ripple;
    }
    let xx=x+465*dol;
    return 1120+96*sin(.0049*xx-.11*t-.62)+54*sin(.0085*xx-.27*t)-156*bell(xx,1081+67*t,338)+ripple;
  }
  const state=sandState(time);
  const lift=profile(state,0,state.p,true)-profile(state,0,state.p);
  const width=f.bind(L(lift/124));
  function dune(q) {
    const t=settling(time),s=state,rng=rand(9305+q);
    const sign=[1,-1,1,-1][q], depth=[856,527,531,408][q];
    const sep=[s.p,993-160*drift+77*sin(t),145+104*sin(.96*t)+163*drift,955-334*drift][q];
    const crest=x=>profile(s,q,x);
    const span=[285,239,195,331][q];
    // Arc-length normal field for an oblique, sinuous edge between the two
    // faces of a moving dune. Sampling from the same field avoids texture slip.
    function divide(u) {
      const a=5.39*u+.45*sin(t*.63+q)*u;
      return sep+sign*span*(-.83*sin(a)-.17*sin(a*2.21)+u*.3+.27*sin(u*4.2+q)*u);
    }
    function surface(x,u) {
      let h=crest(x);
      const warp=sin(.0051*x-t*.52+q+u*1.4)*.115+.062*sin(.009*x+u*2.6-q-t*.93);
      return h+depth*u*(1+warp)+u*(1-u)*(.27*(584-h)+38*cos(.013*x-t));
    }
    const rib=u=>[divide(u),surface(divide(u),u)];
    const ridge=sequence(204,(i,v)=>[-34+v*1270,crest(-34+v*1270)]);
    const body=poly(ridge.concat([[1236,2150],[-34,2150]]),
      grad(sep-390*sign,380,sep+710*sign,740,R,O,G,Y,O));
    const spine=sequence(124,(i,u)=>rib(1.64*u));
    const far=sign>0?-34:1237;
    const shadePts=spine.concat([[far,2300],[far,-300],[sep,-300]]);
    const shadow=new Path2D();shadePts.forEach(([x,y],i)=>i?shadow.lineTo(x,y):shadow.moveTo(x,y));shadow.closePath();
    clip(body,()=>{
      rect(-40,0,1290,1600,grad(0,crest(sep),0,crest(sep)+depth*.58,A(W,.35),A(G,.09),A(R,.53)));
      path(shadow,grad(sep-660*sign,0,sep+68*sign,0,q===0?R:B,B,K,Z));
      
      for(let j=0;j<7;j++){
        const z=(j+1)*.064;
        const end=z+.19+.38*rng(),side=j%2?1:-1;
        cut(z,end,u=>{
          const x=divide(u)+sign*side*(48+19*j+u*108);
          return [x,surface(x,u)]
        },10+11*rng(),side>0?A(W,.16):A(R,.24),42,1.7)
      }
      // A relief stripe grows from the ridge. A separate narrow incision is
      // cut along its lit edge. Vary width along each course, not per screen Y.
      f.signature(()=>{
        let u=.005,j=0;
        while(u<1.56) {
          const axis=divide(u),seed=rng(),pitch=(q===0?5.8:7.4)*(1+u*2.5);
          const a=.41+.58*rng(),oval=sin(u*17-.92*t+q);
          const lightLen=107+543*rng()+130*oval;
          const darkLen=315+680*rng()+310*E(3,6,t),lateral=26*sin(u*24-q-time*.84);
          const from=axis-sign*(darkLen+lateral),to=axis+sign*lightLen;
          const vec=x=>[x,surface(x,u)];
          const near=axis+sign*min(2.8,.22+width*.17);
          if(surface(axis,u)<1400||surface(600,u)<1240) {
            const w0=(1.11+width*(.7+.2*sin(.04*j+u*13)))*a*(.72+u*1.41);
            cut(from,near,vec,w0*1.37,q===0?K:Z,46,.49);
            cut(from+32*sign,axis-sign*(2+seed*68),x=>[x,surface(x,u)-.48*w0],(.38+1.24*rng())*(1+u*1.21),
              j%6===2?A(Y,.8):A(O,.74),38,.74);
            if(j%4===0||u<.09)cut(from,axis-sign*7,x=>[x,surface(x,u)-1.7],.8+u*.73,Y,38);
            const end=to+126*sign*seed;
            cut(near,end,vec,w0*(.49+.27*seed),j%3===0?B:K,44,.83);
            cut(near+7*sign,end-sign*47,x=>[x,surface(x,u)-(.93+.32*w0)],(.66+.124*width)*(.58+u*.93),W,40);
            if(j%3===2)cut(to-21*sign,to+sign*350,vec,1.15+u*3.32,R,24,.64);
            if(j%3!==2){
              const dist=35+126*rng();
              cut(axis-sign*dist,axis+sign*dist*.87,x=>[x,surface(x,u+.002)],width*.41*(1+u),K,18,.59)
            }
          }else {
            rng();if(j%3!==2)rng();
          }
          u+=pitch/depth*(.83+.34*rng());j++;
        }
        // Needles cut along the windward fold. Their direction follows the
        // physical fold even where it loops back across the lateral grooves.
        for(let j=-15;j<14;j++){
          let a=.019+pow(rng(),2)*.2,b=.51+rng()*.88;
          const dist=(j<0?-1:1)*pow(abs(j),1.6)*2;
          cut(a,b,u=>{
            let x=divide(u)+dist*sign*(.26+u);
            return [x,surface(x,u)]
          },j<0?.62+rng()*1.44:1+width*.26,j<0?A(O,.71):j%3===0?K:A(W,.73),79,.73)
        }
        incise(spine,i=>1.8+width*.84*(sin(PI*i)+.1),K);
        stroke(spine,Y,1.25);
      });
      // Old roller ink leaves both little pits of paper and carbon splinters.
      for(let i=0,n=q===0?4250:1760;i<n;i++){
        let u=rng()**2*1.1,x=divide(u)+sign*(rng()-.52)*1640;
        let sz=.38+1.6*rng()**2,dy=.74+1.85*rng()**2;
        const near=sign*(x-divide(u))>0;
        const a=rng(),b=rng(),c=rng();
        if(x<0||x>1202)continue;
        const y=surface(x,u);
        if(y>1204)continue;
        rect(x,y,sz*(1+1.36*c),dy,A(near?(a<.65?K:W):(a<.32?G:B),.25+b*.6));
      }
    });
    stroke(ridge,K,4.2);stroke(ridge,Y,2.11);
    for(let j=0;j<6;j++) {
      const a=sep-404+rng()*411-123*j,b=a+271+rng()*507;
      cut(a,b,x=>[x,crest(x)+j*(2.66+.73*j)],1.4+rng()*2.39,j%2===0?W:K,89)
    }
  }

  function printGrain() {
    const paper=f.memo('stock',()=>C.surface(1200,1200,ctx=>{
      const r=rand(653449),img=ctx.createImageData(1200,1200),data=img.data;
      for(let i=0;i<data.length;i+=4){
        let n=r(),v=r();
        let o=n>.54;
        data[i]=o?255:12;data[i+1]=o?234:9;data[i+2]=o?182:10;
        data[i+3]=7*v+20*v*v*v+(n<.004||n>.996?92:0)
      }
      ctx.putImageData(img,0,0);
      for(let i=0;i<3648;i++){
        let x=1204*r(),y=1204*r(),w=(1+r()**5*9)*.7;
        ctx.fillStyle=A(i%3?K:W,.08+.54*r());
        ctx.fillRect(x,y,w,.4+r()*1.1)
      }
    }));
    g.drawImage(paper,0,0)
  }

  // A grain is marked along its velocity over a fraction of the shutter
  // interval. The longer marks pick out local vorticity in the print.
  function grain(x,y,vx,vy,sz,shade,op){
    if(x< -24||x>1224||y< -24||y>1224||op<.018)return;
    const prev=g.globalAlpha;
    g.globalAlpha=L(op)*prev;
    if(abs(vx)+abs(vy)>2.4)ln(x,y,x+vx,y+vy,shade,sz);
    else rect(x,y,sz,sz,shade);
    g.globalAlpha=prev
  }
  function saltation(q) {
    const r=rand(1839+q*83), n=[8800,3200,3600,2100][q];
    // Steady abrasion starts on the windward slope. As the pressure grows,
    // larger grains launch with a steeper angle and a longer ballistic flight.
    for(let i=0;i<n;i++) {
      const life=.36+1.79*r()**1.8, age=(time+r()*life)%life,u=age/life;
      const t0=time-age,s0=sandState(t0),j=r(),v=r(),h=r(),k=r(),a=r(),b=r();
      let x0=(r()-.22)*1560,xr=r();
      if(q===0&&j<.51)x0=s0.p+(xr-.61)*550;
      const gust=(.21+.79*s0.wind)*(.76+.23*sin(t0*4.4+x0*.012));
      const strength=.91*gust*(.7+.72*v);
      const lift=(16+284*h**3)*strength;
      const vx=(163+419*k)*(.26+.95*gust);
      const slope=(profile(s0,q,x0+3)-profile(s0,q,x0-3))/6;
      let x=x0+vx*age+43*age*age;
      let y0=profile(s0,q,x0);
      const vy=lift+vx*min(.68,max(-.38,-slope))*.86;
      let y=y0-vy*age+(132+119*a)*age*age+9*sin(u*9+i)*u;
      let fade=sin(PI*u)**.49*L(.22+gust*1.29);
      const sz=(.46+2.18*b**3)*(.94+q*.22);
      let shade=a<.23?K:a<.54?G:a<.66?R:W;
      const duration=(.001+v**5*.017);
      grain(x,y,(vx+86*age)*duration,(-vy+(264+238*a)*age)*duration,sz,shade,fade);
    }
  }
  // A stream tube described in Frenet coordinates. Advect both broken cuts
  // and grains along it. Dust separates from the coherent band at its edges.
  function transport(trajectory,seed,radius,strength,speed,amount,marks,reach=1,head=0) {
    if(strength<.006||reach<head+.004)return;
    const r=rand(seed), p=sequence(243,(i,u)=>trajectory(u));
    const normal=p.map(([x,y],i)=>{
      const [a,b]=p[max(i-1,0)],[X,Y]=p[min(i+1,p.length-1)],d=n2(X-a,Y-b);
      return [(Y-b)/d,(a-X)/d]
    });
    function pos(u,off,wand=0) {
      let j=L(u)*(p.length-1),i=min(floor(j),p.length-2),h=j-i;
      let e=sin(PI*u);
      let broad=radius*(.23+.76*e+.2*sin(3.1*u+time*2.3+seed))*off;
      let flutter=radius*(.08+.14*wand)*sin(30*u-8*time+6*off+seed)*e;
      let dy=flutter+broad;
      return [M(p[i][0],p[i+1][0],h)+dy*M(normal[i][0],normal[i+1][0],h),
              M(p[i][1],p[i+1][1],h)+dy*M(normal[i][1],normal[i+1][1],h)]
    }
    opacity(strength,()=>{
      // Gaps in the gold all the way through to the sun. The spiral's
      // physical end runs forward first, the eroded tail follows later.
      for(let j=0;j<marks;j++) {
        const off=(r()-.5)*2.1, a=r(),n=r(),d=r(),u=r();
        const centre=((r()+time*(.54+.73*u)*speed)%1)*1.56-.28;
        const size=.06+a**1.2*.25;
        const low=max(head,centre-size),high=min(reach,centre+size);
        if(high<low)continue;
        const fade=L((high-low)*5);
        const color=d<(seed===715?.28:.15)?K:d<.31?R:d<.49?W:d<.67?Y:G;
        const w=(.38+radius*(n**4)*.29)*(.55+.45*fade);
        cut(low,high,t=>pos(t,off,n),w,A(color,fade*(.18+.72*u)),39,.92)
      }
      for(let j=0;j<amount;j++){
        let a=r(),b=r(),c=r(),d=r(),e=r(),h=r(),wind=r();
        let off=(r()+r()+r()-1.5)*(1+3.72*a**6);
        let u=(b+time*(.63+.75*wind)*speed)%1;
        if(u>reach||u<head)continue;
        const [x,y]=pos(u,off,c),[X,Y0]=pos(min(1,u+.0015),off,c);
        let size=.48+2.16*c**2.5;
        let op=E(head,head+.083,u)*E(reach,reach-.088,u)*(.25+.75*d);
        let shade=e<.18?K:e<.26?R:e<.43?W:e<.64?Y:G;
        let stretch=.43+4.11*h**5;
        grain(x,y,(X-x)*stretch,(Y0-y)*stretch,size,shade,op)
      }
    });
  }
  function vortex(q) {
    const hero=q===0;
    const a=hero?.37:3.56,b=hero?4.67:7.36;
    const t=time-a, tau=t/(b-a);
    const strength=pulse(tau,0,.24,.67,1);
    if(strength<.001)return;
    const free=E(.46,.99,tau);
    const root=hero?state.p:148+366*E(0,.96,tau);
    const height=profile(state,q,root);
    const size=(.29+.71*E(.04,.52,tau))*(hero?.9:.78);
    const cx=root+(hero?143:117)+free*(hero?303:257);
    const cy=max(hero?124:230,height-(hero?78:177)*size-free*(hero?91:109));
    const r=98*size;
    const X=root-297*size,Y0=profile(state,q,X)+4;
    const cutAt=.38;
    const path=u=>{
      if(u<cutAt) {
        const h=u/cutAt,z=1-h;
        return [
          z**3*X+3*h*z*z*(root-125*size)+3*z*h*h*(cx-128*size)+h**3*cx,
          z**3*Y0+3*h*z*z*(height-32*size)+3*z*h*h*(cy+r*1.14)+h**3*(cy+r)
        ]
      }
      const u2=(u-cutAt)/(1-cutAt),angle=(6.65+1.31*E(.22,.87,tau))*u2;
      const radius=r*(1-.85*u2**1.22);
      return [cx+1.49*radius*sin(angle)+u2*27*size,cy+radius*cos(angle)-13*u2*size]
    };
    const reach=.31+.69*E(.03,.5,tau),head=.73*E(.56,.99,tau);
    transport(path,hero?1848:715,32*size,strength,.335,hero?7140:5190,hero?94:82,reach,head);
    // A fraction of the sand bypasses the vortex altogether. As it stretches
    // out, the stream slips across the silhouette and out through the frame.
    transport(u=>[
      M(root-326*size,cx+756,u),
      M(Y0+9,cy-21-size*67,u)+size*(-68*sin(PI*u)+21*sin(3*PI*u-time*2)*sin(PI*u))
    ],hero?327:123,26*size,strength*.81,.54,3850,61,
      .41+.59*E(.11,.52,tau),.63*E(.67,1,tau));
  }
  function gust(q) {
    const s=state,t=s.t;
    const amp=[.35+.55*s.wind,.2+.54*s.wind,.19+.63*s.wind,.09+.38*s.wind][q];
    for(let j=0;j<2;j++) {
      let a=-480+94*j+48*sin(1.8*t+q);
      const offset=(j?87:49)*(1.12+.49*sin(t*2.5+q))*amp;
      const base=x=>profile(s,q,x);
      transport(u=>{
        let x=M(a,1630,u);
        return [x,base(x)-offset*(.37+.36*sin(.011*x-4.4*t+q*7)+.64*sin(.0049*x-2*t+j*3.9))-.31*offset]
      },61+q*149+j,8+offset*.14,amp*(j?.56:.82),.29,950,17)
    }
  }
  function spill() {
    // For each ledge, locate unveiling by intersecting its actual projected
    // height with the upstream sand profile. No guessed start-frame offsets.
    const ledges=[
      [.96,514,347,1],[.96,665,349,.8],[.96,556,403,.54],
      [.96,446,387,.78],[.96,750,389,.69],[.96,819,470,.79],
      [.96,282,582,.7],[.96,189,550,.66],[.96,924,569,.7],
      [1.03,455,511,.8],[1.03,520,553,.76],[1.03,749,515,.95],
      [1.03,792,554,.61],[1.03,610,760,.51],[1.03,873,667,.6],
      [1.03,303,643,.67],[1.03,1045,649,.75]
    ];
    for(const [d,x,y,k] of ledges) {
      let a=2.62,b=7.68;
      for(let j=0;j<12;j++){
        const mid=(a+b)*.5,[X,Y]=project(mid,d,x,y);
        if(Y<profile(sandState(mid),0,X))b=mid;else a=mid;
      }
      const age=time-b,r=rand(634+x);
      if(age<0||age>2.51)continue;
      world(d,()=>{
        for(let j=0;j<372;j++){
          const a=r(),b=r(),v=r(),z=r(),c=r(),off=r()+r()-1;
          const t0=age-(1-Math.sqrt(a))*1.83;
          if(t0<0||t0>.71)continue;
          const vx=(.15+.85*b)*110*state.wind;
          const h=18*c+208*t0;
          const X=x+off*(13+t0*39)*k+vx*t0**1.24,Y0=y+t0*h-4;
          const sz=.5+1.86*v**2;
          const op=E(.71,.42,t0)*E(2.51,.72,age);
          grain(X,Y0,vx*.011,(h+208*t0)*.024*z,sz,c<.24?K:c<.54?O:c<.78?G:W,op)
        }
      });
    }
  }

  // Fracture faces sit in front of the old bridge. Only their upper parts
  // can clear the last fold of sand. Stones at the edge parallax fastest.
  function rubble(x,y,w,h,seed) {
    const rng=rand(seed);
    for(let i=0;i<39;i++) {
      const xx=x+(rng()-.5)*w,yy=y+h*rng();
      const size=(.07+rng()**2*.28)*w;
      const pts=[[xx-size*.57,yy+15],[xx-size*.4,yy-size*.27],[xx+size*.13,yy-size*.42],
        [xx+size*.46,yy-size*.19],[xx+size*.6,yy+size*.22],[xx+size*.5,yy+size*.62],[xx-size*.4,yy+size*.55]];
      poly(pts,K,K,2);
      poly([pts[0],pts[1],pts[2],[xx-size*.09,yy],[xx-size*.23,yy+size*.51]],i%2?R:O);
      stroke(pts.slice(1,4),G,1.48);
      for(let j=0;j<5;j++) {
        const zz=yy+j*size*.032;
        ln(xx-size*.28,zz,xx+size*rng()*.4,zz-size*.07,A(i%2?G:K,.69),1.04)
      }
    }
  }
  function ruins() {
    world(1.33,()=>plate('ruins',-530,531,2110,774,1.3,()=>{
      for(const [x,y,w,h,a] of [[19,644,82,358,.12],[178,777,47,221,-.33],
                                  [1020,801,48,161,.17],[1154,674,73,358,-.24],[1220,763,64,224,.13]]) {
        place(x,y,a,1,1,()=>{
          column(0,0,w,h,true);
          motif(0,w*.65,w*.84,w*.21,6,Y);
          ledge(0,w*.55,w*.93,w*.094,G);
          ledge(0,w*.86,w*.94,w*.086,G);
          poly([[-.31*w,.49*w],[.11*w,.89*w],[-.075*w,1.17*w],[.17*w,1.47*w],
              [-.17*w,1.17*w],[0,.93*w]],K);
          stroke([[-.31*w,.49*w],[.12*w,.88*w],[-.07*w,1.17*w],[.12*w,1.4*w]],O,1.51)
        })
      }
      rubble(50,803,163,112,71);rubble(197,863,196,111,75);
      rubble(330,894,137,125,103);
      rubble(1034,903,165,117,190);rubble(1139,792,247,165,193);
    }));
  }

  // The main precipice was buried up to the vault. Recesses retain small
  // drifts after the main sand front has gone past. Keep these in the same
  // space as the stairs so no patch can skate on its supporting stone.
  function silt() {
    const r=rand(2611);
    function pocket(x0,x1,base,h,lit=true) {
      let phi=r()*TAU,lean=.26+.49*r();
      const y=u=>base-h*pow(max(0,sin(PI*u)),1.4)*(.37+.53*bell(u,lean,.32)+.09*sin(phi+13*u));
      const run=u=>[M(x0,x1,u),y(u)];
      poly(sequence(47,(i,u)=>run(u)),grad(x0,base-h,x0,base+1,lit?Y:O,lit?O:R,lit?R:B));
      cut(0,1,run,.93,lit?Y:O,47);
      for(let j=0;j<3;j++){
        let a=.05+.12*r(),b=.73+.26*r(),v=.18+j*.27;
        cut(a,b,u=>[M(x0,x1,u),M(y(u),base,v)],.64+r(),j%2===0?K:O,29)
      }
      for(let j=0;j<58;j++){
        let u=r(),a=M(x0,x1,u),b=M(y(u),base,r());
        rect(a,b,1.8*r()+.24,r()+.35,j%3===0?B:Y)
      }
    }
    pocket(469,565,508,7);pocket(628,743,510,11,false);
    pocket(499,578,753,10);pocket(636,713,753,7,false);
    pocket(463,536,791,6);
    pocket(641,766,852,5,false);
    pocket(424,510,871,6);
    pocket(447,602,937,9);pocket(558,778,968,16,false);
    for(let j=0;j<380;j++){
      let y=779+173*r(),sd=r()<.5?1:-1,xx=600+sd*(29+r()*(72+(y-779)*.41));
      rect(xx,y,1+r()**2*4.3,.64+r()**2*1.62,sd>0?R:j%2?G:O)
    }
    // Missing and loosened stones. Chips are dark tears with only one lit edge.
    for(let [x,y,k] of [[401,544,.87],[488,551,.66],[730,558,.71],[492,720,.76],[782,598,1.07],[691,684,.79],[858,672,.91],[280,646,.73]]) {
      place(x,y,0,k,k,()=>{
        const tear=[[0,0],[9,6],[8,20],[13,29],[4,39],[9,50],[3,66],[14,51],[9,38],[20,28],[14,22],[17,9],[21,0]];
        poly(tear,K);stroke(tear.slice(0,6),O,1.35);
        stroke([[8,20],[-1,26],[-3,34],[-13,41]],Z,1.89);
        stroke([[14,51],[21,58],[15,77],[18,82]],B,1.27)
      })
    }
  }
  function motes() {
    const r=rand(5418);
    const active=E(3.6,5.2,time);
    if(active<.001)return;
    // Long, low sheets of dust cross in front of the lower precinct. Broken
    // parallel streaks pick out the left-to-right motion even as the wind dies.
    const fall=pulse(time,3.65,5.34,6.71,8.85);
    for(let j=0;j<3;j++) {
      const y=[821,913,754][j]-42*drift;
      const x=[-1560,-2332,-1044][j]+(time-2.94)*(197+j*65);
      opacity((.08+.24*fall)*active,()=>{
        C.stain(g,x+535,y,677,50,0,G,.71);
        for(let i=0;i<21;i++) {
          const start=x+r()*559,h=y+(r()-.5)*77,speed=r()*92,end=start+40+677*r();
          cut(start+speed*time,end+speed*time,u=>[u,h+12*sin(.0052*u-3*time+j)+4*cos(.018*u-5*time)],.51+4*r()**2,i%5?Y:W,37)
        }
      })
    }
    for(let j=0;j<1124;j++){
      let p=r(),s=r(),k=r(),u=r(),v=r(),psi=r()*TAU;
      const age=(p+time*(.18+.41*u))%1;
      const x=-230+age*1752;
      const y=646+s*534-k*302+29*sin(time*3.15+psi)+41*cos(age*TAU*1.3+psi);
      const sz=.31+1.85*v**4;
      const mask=(.37+.63*fall)*active*sin(age*PI)*(.62+.38*cos(psi+time*2.46));
      if(j%91===0)opacity(mask,()=>star(x,y,3+v*6,W));
      else grain(x,y,1.85+fall*v*9,cos(psi+time*2.58)*1.85,sz,j%4===0?G:W,mask);
    }
  }
  function glints() {
    world(1.03,()=>{
      const shine=pulse(time,6.71,7.84,7.91,9.42),x=600,y=538;
      C.stain(g,x,y,56,50,0,G,.26*shine);
      C.stain(g,x,y,15,15,0,S,.67*shine);
      opacity(shine*.76,()=>{
        star(x,y,9+shine*10,S);
        cut(x-95,x+88,u=>[u,y],1.44,S,41)
      });
      // Keeping the aperture narrow makes the long empty passage readable.
      const slit=E(6.44,8.68,time);
      C.stain(g,591,738,9,35,0,Y,.48*slit);
      opacity(.7*slit,()=>{
        poly([[590,737],[593,727],[593,746],[579,749],[590,744]],W);
        for(let j=0;j<10;j++) {
          let y=751+6.7*j+.23*j*j;
          cut(576-j*2.3,594+j*.66,x=>[x,y],1.48,A(Y,1-j/10),10)
        }
      });
    })
  }
  backdrop();
  metropolis();
  ruins();
  glints();
  spill();
  motes();
  for(let q=0;q<4;q++){
    saltation(q);
    dune(q);
    gust(q);
    if(q===0||q===2)vortex(q)
  }
  printGrain()
}

