// 水印 · 翠   /   In the reed bed
// One take. Times below are frames. Positions are in pond space, y = 0 at the water.
function draw(g, f) {
  "use strict";
  const {sin, cos, atan2, sqrt, hypot, PI, pow, floor, abs, min, max, exp} = Math;
  const D=PI/180, TAU=2*PI, n=f.frame, P=f.P, w=f.w, h=f.h;
  const clamp=(x,a=0,b=1)=>max(a,min(b,x)), lerp=(x,y,k)=>x+(y-x)*k;
  function smooth(a,b,x){let q=clamp((x-a)/(b-a));return q*q*(3-2*q)}
  const plus=([x,y],[a,b])=>[x+a,y+b], minus=([x,y],[a,b])=>[x-a,y-b],
        mul=([x,y],k)=>[x*k,y*k], norm=([x,y])=>{let d=hypot(x,y)||1;return [x/d,y/d]},
        normal=([x,y])=>[-y,x], polar=(a,L=1)=>[L*cos(a),L*sin(a)],
        rot=([x,y],a)=>[x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)],
        blend=([x,y],[a,b],k)=>[lerp(x,a,k),lerp(y,b,k)], mix=(a,b,x)=>C.tint(a,b,clamp(x)),
        alpha=(col,a)=>C.alpha(col,clamp(a));
  function rnd(s) { let z=s|0; return ()=>{z=(Math.imul(z,1664525)+1013904223)|0;return (z>>>0)/4294967296} }
  function cubic(A,B,M,N,t) {let r=1-t;return [A[0]*r**3+3*B[0]*r*r*t+3*M[0]*r*t*t+N[0]*t**3,A[1]*r**3+3*B[1]*r*r*t+3*M[1]*r*t*t+N[1]*t**3]}
  function quad(A,B,V,t){return blend(blend(A,B,t),blend(B,V,t),t)}
  // Shape-preserving Hermite curve. One unbroken clock also drives the displaced water.
  function curve(list,t,k=1) {
    let m=list.length-1,i=0;
    if(t<=list[0][0])return list[0][k];
    if(t>=list[m][0])return list[m][k];
    while(t>list[i+1][0])i++;
    function slope(j){return (list[j+1][k]-list[j][k])/(list[j+1][0]-list[j][0])}
    function tangent(j){if(!j||j===m)return slope(j?m-1:0);let a=slope(j-1),b=slope(j);return a*b>0?2*a*b/(a+b):0}
    let l=list[i+1][0]-list[i][0],u=(t-list[i][0])/l;
    return lerp(list[i][k],list[i+1][k],u*u*(3-2*u))+u*(1-u)*l*((1-u)*tangent(i)-u*tangent(i+1));
  }
  function pointOn(path,t){return [curve(path,t,1),curve(path,t,2)]}
  const pj=(points,closed=true)=>{let path=new Path2D();path.moveTo(...points[0]);for(let i=1;i<points.length;i++)path.lineTo(...points[i]);if(closed)path.closePath();return path};
  function paint(path,c,edge,b=1){
    if(typeof path==="string")path=new Path2D(path);
    if(c){g.fillStyle=c;g.fill(path)}if(edge&&b>0){g.strokeStyle=edge;g.lineWidth=b;g.stroke(path)}
    return path
  }
  const poly=(a,c,s,b)=>paint(pj(a),c,s,b), save=fn=>{g.save();fn();g.restore()},
    place=(q,a,fn,sx=1,sy=sx)=>save(()=>{g.translate(...q);g.rotate(a);g.scale(sx,sy);fn()}),
    clip=(p,fn)=>save(()=>{g.clip(typeof p==="string"?new Path2D(p):p);fn()}),
    rect=(x,y,a,b,c)=>{g.fillStyle=c;g.fillRect(x,y,a,b)},
    dot=(x,y,a,b,c,theta=0,edge,l=1)=>{
      if(a<.01||b<.01)return;g.beginPath();g.ellipse(x,y,a,b,theta,0,TAU);
      if(c){g.fillStyle=c;g.fill()}if(edge&&l>0){g.strokeStyle=edge;g.lineWidth=l;g.stroke()}
    };
  function grad(x,y,u,v,...cols){
    let r=g.createLinearGradient(x,y,u,v);
    cols.forEach((c,i)=>Array.isArray(c)?r.addColorStop(...c):r.addColorStop(i/(cols.length-1),c));return r
  }
  function glow(x,y,r,...cols){
    let v=g.createRadialGradient(x,y,0,x,y,r);
    cols.forEach((c,i)=>Array.isArray(c)?v.addColorStop(...c):v.addColorStop(i/(cols.length-1),c));return v
  }
  function stroke(a,c,b){if(b>0)paint(Array.isArray(a)?pj(a,false):a,null,c,b)}
  function bow(A,M,B,c,d) {
    let p=new Path2D();p.moveTo(...A);p.quadraticCurveTo(...M,...B);stroke(p,c,d)
  }
  function nib(A,M,B,W,col,th=1) {
    let T=mul(normal(norm(minus(B,A))),W*.5),p=new Path2D();p.moveTo(...A);
    p.quadraticCurveTo(...plus(M,mul(T,th)),...B);p.quadraticCurveTo(...minus(M,mul(T,2-th)),...A);paint(p,col)
  }
  function brush(at,radius,color,len=20){
    let l=[],r=[];
    for(let j=0;j<=len;j++){
      let u=j/len,X=at(u),T=norm(minus(at(min(1,u+.01)),at(max(0,u-.01)))),N=mul(normal(T),radius(u));
      l.push(plus(X,N));r.unshift(minus(X,N))
    }
    return poly(l.concat(r),color)
  }
  function drip(p,r,a,st=1,weight=1,tone=P.ivory) {
    if(r<.2||weight<=.01)return;
    const [x,y]=p,U=polar(a,r*st),N=polar(a+PI*.5,r);
    if(r<2.4){dot(x,y,r*st,r,alpha(tone,weight),a);return}
    let path=new Path2D();path.moveTo(...minus(p,mul(U,1.5)));
    path.bezierCurveTo(...plus(minus(p,U),N),...plus(plus(p,U),mul(N,1.55)),...plus(p,U));
    path.bezierCurveTo(...minus(plus(p,U),mul(N,1.55)),...minus(minus(p,U),N),...minus(p,mul(U,1.5)));
    paint(path,alpha(P.wash,.52*weight),alpha(P.ridge,.8*weight),.55);
    let k=plus(minus(p,mul(N,.46)),mul(U,.28));
    dot(...k,r*.56*st,r*.27,alpha(tone,weight),a-.3);
    let e=plus(p,mul(N,.65));dot(...e,r*.28,r*.17,alpha(tone,.6*weight),a);
  }

  // Fixed grips on the branch and on the lower bill.
  const perch=[10,-676], headRoot=[93,-21];
  const poses=[ // frame, thorax x y, thorax & bill pitch, open wing, stroke, tail incidence, spread
    [0,0,-761,-48,10,0,0,-5,.10],
    [12,.5,-764,-49,8,0,0,-4,.08],
    [21,3,-760,-47,18,0,0,-3,.11],
    [36,7,-757,-44,23,0,0,-8,.09],
    [43,3,-753,-41,23,.016,0,-11,.11],
    [49,15,-736,-32,29,.09,.25,-14,.19],
    [54,50,-747,-13,29,.67,.92,-12,.51],
    [57,79,-744,-1,31,1,.98,-8,.66],
    [65,167,-692,25,43,.94,-.79,-11,.74],
    [70,233,-617,38,53,.49,-.26,-9,.36],
    [76,318,-494,49,61,.09,.16,-7,.07],
    [84,424,-303,57,67,.005,.04,-4,.03],
    [92,520,-89,59,68,0,0,-1,.02],
    [98,581,54,57,65,0,0,2,.02],
    [106,652,190,51,58,0,0,2,.04],
    [115,735,292,41,47,.035,0,4,.07],
    [122,818,363,30,39,.042,.24,5,.11],
    [130,914,424,20,32,.075,.1,6,.20],
    [139,1043,470,10,19,.24,.26,10,.36],
    [149,1200,472,-5,5,.48,.72,11,.53],
    [158,1333,427,-17,-16,.59,-.68,11,.81],
    [171,1500,300,-39,-38,.17,-.40,7,.44],
    [179,1585,209,-47,-41,.22,.25,5,.33],
    [189,1680,99,-49,-41,.39,.64,1,.29],
    [199,1780,-35,-54,-35,.64,-.49,4,.61],
    [205,1838,-116,-51,-30,.74,-.66,8,.71],
    [213,1910,-220,-48,-27,.92,.61,7,.55],
    [220,1986,-311,-43,-21,1,.98,11,.61],
    [226,2061,-380,-38,-15,.99,.76,11,.56],
    [236,2193,-432,-24,-10,.99,-.83,12,.69],
    [246,2334,-461,-14,-5,.90,.39,10,.58],
    [253,2452,-466,-7,-4,1,.98,5,.46],
    [265,2669,-483,-4,-3,.94,-.69,4,.32],
    [276,2863,-478,-3,-2,.97,.65,3,.30],
    [283,2991,-472,-7,-4,1,.99,4,.31],
    [298,3282,-490,-8,-3,.98,.83,1,.24],
    [302,3363,-492,-7,-3,.97,.76,1,.23]
  ];
  function state(t) {
    let key=k=>curve(poses,t,k),a=key(3)*D,b=key(4)*D,O=[key(1),key(2)];
    const extension=2.4*sin(.204*t)*(1-smooth(40,52,t)),
      head=plus(O,rot([headRoot[0]+extension,headRoot[1]+sin(.14*t)*1.3],a));
    let gap=curve([[0,.2],[109,.4],[121,6],[126,18],[129,15],[131,7],[299,7]],t);
    return {t,O,a,b,open:key(5),stroke:key(6),tail:key(7)*D,spread:key(8),head,gap,
      tip:plus(head,rot([214,5],b)),grip:plus(head,rot([181,17],b))};
  }
  const catchTime=129, B=state(n), catchAt=state(catchTime).grip;
  function fishState(t) {
    let dt=t-catchTime,k=smooth(122,129,t),v=state(t),
      p=blend([catchAt[0]+dt*(3.6+.035*dt),catchAt[1]+dt*.4+9*sin(dt*.11)],v.grip,k),
      a=D*curve([[0,1],[96,-8],[108,-5],[123,2],[129,6],[134,24],[140,52],[151,72],[166,59],[177,52],[187,70],[196,80],[203,64],[219,58],[235,73],[251,63],[270,72],[282,65],[299,69]],t);
    return {p,a,t}
  }
  const F=fishState(n);
  function immersion(t) {
    let u=fishState(t);
    return plus(u.p,rot([0,20],u.a))[1]
  }
  function pass(fn,a,b) {
    let sign=fn(a)>0; for(let i=0;i<19;i++){let t=(a+b)/2;if((fn(t)>0)===sign)a=t;else b=t}return(a+b)/2
  }
  const events=f.memo("surface-events",()=>{
    const t0=pass(t=>state(t).tip[1],70,100),t1=pass(t=>state(t).O[1],90,108),
          t2=pass(immersion,160,200),t3=pass(t=>state(t).O[1],188,202);
    return [[t0,state(t0).tip[0]],[t1,state(t1).O[0]],[t2,fishState(t2).p[0]],[t3,state(t3).O[0]]]
  });
  const [[enter,x0],[sink,x1],[leave,x2],[breakT,x3]]=events;
  const stamped=f.bind(clamp((22-immersion(n))/95));
  const camera=[ // offsets are relative to the thorax, not the moving head
    [0,77,4,2.12],[29,85,5,2.29],[42,86,9,2.22],[56,62,-42,1.52],
    [66,74,64,1.49],[77,89,91,1.62],[86,73,81,1.68],[96,73,68,1.58],
    [104,93,66,1.51],[114,124,79,1.70],[125,157,65,2.04],
    [134,161,53,2.16],[145,107,17,1.81],[155,95,-10,1.65],[171,86,-77,1.64],
    [182,80,-66,1.72],[193,64,-68,1.73],[202,60,-54,1.64],
    [212,25,-41,1.48],[222,19,-35,1.51],[236,56,14,1.58],
    [250,40,-69,1.54],[264,48,25,1.57],[282,40,-68,1.49],[299,31,-64,1.56]
  ];
  const z=curve(camera,n,3),[cx,cy]=plus(B.O,pointOn(camera,n)),xl=cx-610/z,xr=cx+610/z,yt=cy-610/z,yb=cy+610/z;
  const screen=(x,y)=>[600+(x-cx)*z,600+(y-cy)*z];
  const waterAge=n-leave,airHeight=screen(0,0)[1],bank=-149-167*smooth(216,283,n);
  g.lineCap="round";g.lineJoin="round";


  // The press: two scales of soft buckling and the tooth of a dry, uncoated paper.
  // Sampling a constant height field keeps the print steady under a moving subject.
  function paperFinish() {
    const W=g.canvas.width,H=g.canvas.height,L=W*H;
    const rough=f.memo("ivory-stock-"+W+"x"+H,()=>{
      let R=rnd(3119),grain=new Int16Array(L),dx=new Int16Array(L),dy=new Int16Array(L);
      function field(size){
        const pitch=1+Math.ceil(W/size),rows=1+Math.ceil(H/size);
        let a=Float32Array.from({length:pitch*rows},()=>R()*2-1);
        return (x,y)=>{let u=x/size,v=y/size,i=(u|0)+pitch*(v|0);u-=u|0;v-=v|0;
          u=u*u*(3-2*u);v=v*v*(3-2*v);
          return lerp(lerp(a[i],a[i+1],u),lerp(a[i+pitch],a[i+pitch+1],u),v)}
      }
      let s=W/1200,A=field(107*s),J=field(29*s),K=field(9*s),T=field(3*s),V=field(1.4*s),X=field(12*s),Y=field(10*s),Z=field(3.6*s);
      for(let k=0;k<L;k++){
        let y=k/W|0,x=k-y*W,u=R()+R()+R()-1.5,v=R()-.5,small=V(x,y),
          qx=(x-W*.5)/W,qy=(y-H*.48)/H;
        grain[k]=floor(7*A(x,y)+4.5*J(x,y)+5*K(x,y)+6*T(x,y)+6*small+u*12.6+v*2.7-90*pow(qx*qx+qy*qy,2));
        dx[k]=Math.round((X(x,y)*.76+T(x,y)*.61+.37*small+.52*v)*s*256);
        dy[k]=Math.round((Y(x,y)*.71+Z(x,y)*.63+.37*small+.51*u)*s*256)
      }
      return {grain,dx,dy}
    });
    const image=g.getImageData(0,0,W,H),src=new Uint8ClampedArray(image.data),dst=image.data,{grain,dx,dy}=rough;
    for(let i=0;i<L;i++){
      const j=i*4,row=i/W|0,col=i-row*W,
        X=max(0,min(W*256-257,col*256+dx[i])),Y=max(0,min(H*256-257,row*256+dy[i])),
        sx=X&255,sy=Y&255,a=256-sx,b=256-sy,m=4*((X>>8)+W*(Y>>8)),o=m+W*4;
      const f0=a*b,f1=sx*b,f2=a*sy,f3=sx*sy, tint=grain[i]*(.5+src[j+1]*.004);
      for(let k=0;k<3;k++) {
        const q=(src[m+k]*f0+src[m+k+4]*f1+src[o+k]*f2+src[o+k+4]*f3)/65536;
        dst[j+k]=q*.86+src[j+k]*.14+tint*(k===0?.91:1)
      }
    }
    g.putImageData(image,0,0)
  }

  // Large, blurred pools of wash, fixed to the distant landscape.
  function skyWash(){
    let X=789-.105*cx+14*sin(n*.009)+252*smooth(222,297,n),Y=322-.19*(cy+760),r=231*pow(z/1.9,.47);
    let horizon=screen(0,bank)[1],size=max(700,horizon);
    rect(-5,-5,1210,1210,grad(0,-85,70,size,"#021B2A","#064355","#126B71","#599D95","#A6CEB5"));
    dot(X,Y,r*2.5,r*2.5,glow(X,Y,r*2.5,alpha("#DEFFD5",.55),alpha("#9DDDBD",.29),alpha("#6DE5C8",.08),alpha("#84EBCF",0)));
    let mseed=rnd(78);
    dot(X,Y,r+6,r+6,alpha(P.cream,.24));dot(X,Y,r+3,r+3,alpha(P.ivory,.4));
    dot(X,Y,r,r,grad(X,Y-r,X-25,Y+r,"#FFFAE0","#FFF2C4","#F5D995"));
    let m=new Path2D();m.arc(X,Y,r,0,TAU);
    clip(m,()=>{
      for(let i=0;i<180;i++){
        let a=mseed()*TAU,d=mseed()*r*1.1,r1=(mseed()**3*44+3)*z/1.7;
        let x=X+cos(a)*d,y=Y+sin(a)*d;
        dot(x,y,r1,r1*.87,alpha(i%3?"#E3BB78":P.cream,mseed()*.081),a);
      }
    });
    // Ragged flecks in the disk and thin filaments crossing its lower edge.
    for(let i=0;i<8;i++){
      let a=mseed()*TAU,d=r+4+mseed()*3;
      let p=new Path2D();p.arc(X,Y,d,a,a+.09+mseed()*.77);
      stroke(p,alpha(P.ivory,.35),.8+i%2)
    }
    for(let i=0;i<18;i++){
      let y=Y+r*(.1+1.6*mseed()),x=mseed()*1930-.05*cx+n*.29-380,
          L=140+mseed()*680,k=1.2+mseed()*23;
      let col=i%3?"#18666D":P.cream,al=.03+mseed()*.12;
      if(i===2||i===5){x=X+r*.57+(n-180)*.29;y=Y+r*(i===2?.66:.85);L=620;k=i===2?22:43;al=.25;col="#477D77"}
      for(let j=0;j<6;j++){
        let s=(mseed()-.5)*L*.64,dy=(mseed()-.5)*k*1.7;
        nib([x-L*.59+s,y+dy],[x+s,y+dy-2],[x+L*.59+s,y+dy-6],k*(j===0?1:mseed()*.5),alpha(col,al*(j===0?1:.57)))
      }
    }
    // Misted, torn shorelines. Their projected heights are tied to the lake, not the moon.
    if(horizon<1750){
      for(let j=0;j<4;j++){
        let a=[],u=cx*(.15+j*.11),base=horizon-17-j*5,H=(158-j*32)*z;
        for(let x=-8;x<=1216;x+=7){
          let v=x+u+521*j,
            peak=.41+.19*sin(v*.006)+.16*sin(v*.012+4.7)+.055*sin(v*.037)+.021*cos(v*.086);
          a.push([x,base-H*peak-mseed()*6])
        }
        let c=["#246F77","#185C68","#114854","#063747"][j];
        poly(a.concat([[1210,horizon+1],[-30,horizon+1]]),grad(0,base-H,0,horizon,alpha(c,.8),alpha(c,.75),alpha("#4B8D86",.29)));
        if(j>0)for(let k=0;k<180;k++){
          let id=floor(mseed()*(a.length-1)),[x,y]=a[id],ht=(mseed()**2*32+5)*(j*.3+.3);
          nib([x-3,y+4],[x+3,y-ht*.47],[x+3,y-ht],ht*.25,alpha(c,.27))
        }
      }
    }
    let R=rnd(435);
    for(let j=0;j<118;j++){
      const x=(R()*2500+2200-cx*.33+n*R()*.35)%2500-500,y=R()*1510-120-(cy+705)*.41+sin(n*.03+j)*5,
        d=(.24+.68*R()+2*R()**5),k=clamp(.4+.34*sin(n*.051+j*6.21));
      if(y>horizon)continue;
      dot(x,y,d*.8,d,alpha(P.ivory,k));
      if(d>1.8)dot(x,y,d*6,d*6,glow(x,y,d*6,alpha("#FFCA68",k*.51),alpha("#FFC367",0)))
    }
    return [X,Y,r]
  }
  function lake([moonX,moonY,moonR]){
    if(yb<bank-18||yt>6)return;
    const mx=(moonX-600)/z+cx;
    rect(xl-2,bank,xr-xl+4,13-bank,grad(0,bank,0,10,"#2D8081","#1B777E","#0A505D","#06424E"));
    for(let i=0;i<2;i++){
      let gw=moonR*(1+i*.6)/z;
      rect(mx-gw*1.9,bank,3.8*gw,6-bank,grad(mx-gw*1.9,0,mx+gw*1.9,0,alpha("#F8D685",0),alpha("#F4D884",i?.17:.36),alpha("#F8D685",0)))
    }
    const R=rnd(369);
    for(let j=0;j<950;j++){
      let x=R()*2140-1070+cx*.71+474,y=bank*(1-R()),u=1-y/bank;
      x+=sin(n*.019+R()*TAU)*10;
      let thickness=.32+R()*1.3;
      const k=clamp(.9-abs(x-mx)*z/(moonR*1.35)),v=sin(n*.15+y*.64+x*.12),
        c=R()<k*k*1.6?P.ivory:(R()<.56?P.ridge:P.ink),
        d=3+R()**2*(27+74*u),a=R()*(c===P.ivory?.65:.31)+.04;
      if(x<xl-140||x>xr+140)continue;
      dot(x,y+.7*v,d*(.8+.2*cos(v)),thickness*(.45+u),alpha(c,a),v*.014);
    }
    for(let j=0;j<240;j++){
      let d=(R()+R()-1)*124,x=mx+d+17*sin(n*.02+j),y=(bank+3)*(1-R()),
          a=clamp(.45+.4*sin(j*71+n*.13))*(1-abs(d)/165);
      dot(x,y,(.8+R()**2*22),.33+R(),alpha(P.ivory,a))
    }
  }
  function leaf(A,Z,twist,width,col,rim,tip=true) {
    let mid=blend(A,Z,.51),H=plus(mid,mul(normal(norm(minus(Z,A))),twist));
    nib(A,H,Z,width,col,1.28);
    if(rim)bow(A,plus(H,mul(normal(norm(minus(Z,A))),width*.56)),Z,rim,width*.029+.2);
    if(tip)bow(A,H,quad(A,H,Z,.95),alpha("#9DD8AA",.22),width*.034)
  }
  function willow(x,y,k,seed,rot0,light){
    let R=rnd(seed),sway=sin(n*.037+seed)*.045,co=light?"#356966":"#042935";
    place([x,y],rot0*D+sway,()=>{
      let stem=t=>cubic([0,0],[154,24],[307,63],[412+sin(n*.03)*12,227],t);
      brush(stem,t=>3.1*pow(1-t,1.4)+.19,co);
      for(let i=0;i<16;i++){
        let t=.085+i*.056+.025*R(),p=stem(t),s=i%2===0?1:-1,
            d=(124-60*t)*(.7+.75*R()),ang=.36+1.23*t+.62*s+R()*.31+sway*3+.1*sin(n*.03+i*.7),
            L=plus(p,polar(ang,d)),q=blend(p,L,.13);
        bow(p,blend(p,L,.1),q,co,1.2);
        const c=mix(co,light?"#598E73":"#0A5756",R()*.71);
        leaf(q,L,(.09+R()*.26)*s*d,d*(.11+R()*.13),c,alpha(P.ridge,.17+.2*R()));
        if(i===7||i===11)drip(plus(L,[0,2.8]),2.4,1.53,1.12,.85)
      }
    },k)
  }


  function eelgrass(x,y,len,width,bend,seed,fg){
    if(x>xr+190||x<xl-190)return;
    const phase=seed*.87+n*.027;
    const edge=u=>[x+bend*u+(sin(phase+u*6.3)*34+sin(u*4.4+seed)*15)*u,y-len*u];
    const w0=u=>width*(.55+.45*cos(8*u+phase))*(1-u**4);
    const green=fg?"#031F29":"#063845";
    brush(edge,w0,grad(x,y,x,y-len,alpha(green,fg?.86:.43),alpha(fg?"#0A4449":"#106264",fg?.97:.42),alpha("#2D9C89",fg?.57:.31)),32);
    brush(u=>plus(edge(u),[w0(u)*.73,0]),u=>.25+sin(PI*u)*width*.085,alpha("#8CD8A1",fg?.53:.21))
  }
  function weeds(front){
    if(yb<377)return;
    const R=rnd(front?535:42);
    for(let i=0;i<8;i++){
      let x=i*352+(front?-80:0)+R()*107+(cx-1180)*(front?-.41:.29);
      let y=917+R()*130+(cy-300)*(front?-.12:.13);
      for(let j=0;j<12;j++){
        let k=(j-6)/6,u=R()*.74+.28;
        eelgrass(x+k*83,y+11*R(),(front?319:493)*u,6+R()*14,(k-.23)*148,31*i+j,front)
      }
    }
  }
  function below(){
    if(yb<-7)return;
    let Y=max(-15,yt-8),L=xl-5,W=xr-xl+10;
    rect(L,Y,W,yb-Y+12,grad(1000,-20,1010,933,"#3CA79F","#086B76","#075164","#073D52","#041E33","#021622"));
    // Refracted fan of light. Adjacent slivers share the same travelling wave.
    const R=rnd(7209);
    for(let i=0;i<62;i++){
      let X=370+R()*2420,u=sin(X*.034-n*.057),k=.2+.6*R(),
        p=X+12*u+(cx-1100)*.38,
        tilt=(1180-p)*-.11-.24+.04*cos(X*.17+n*.015),
        reach=-290+(p-cx)*.21+21*sin(n*.024+i),
        d=2+51*R()**3,ht=536+450*R(),br=.08+R()*.22;
      if(p<xl-235||p>xr+669)continue;
      poly([[p,-10],[p+d,-10],[p+d*2+reach+44,ht],[p+reach-67,ht]],
        grad(p,0,p,ht,alpha("#9FF8CB",br*k),alpha("#85E8C6",br*k*.46),alpha("#BCFEDD",0)))
    }
    if(yt<157){
      for(let i=0;i<350;i++){
        let x=R()*2700+60+(cx-1400)*.31,y=1+R()**1.92*139;
        let k=sin(n*.079+x*.019+y*.07),d=12+R()*65,sw=.6+R()*6;
        if(x<xl-170||x>xr+170)continue;
        nib([x-d,y+k*3],[x,y-3*k],[x+d,y+1.5*k],sw,alpha(i%2?P.ridge:P.ink,.21*(1-y/146)))
      }
    }
    weeds(false);
    const mote=rnd(2235);
    for(let j=0;j<1850;j++){
      let x=mote()*2630+(cx-1200)*.18+13*sin(n*.018+j*3.3);
      let y=mote()*972-n*(.01+mote()*.20)+8*sin(j+n*.021);
      let size=.24+mote()**3*1.5,k=.15+.7*mote();
      if(x<xl-15||x>xr+15||y<0||y>yb+11||y<yt-11)continue;
      let a=k*(.72+.28*cos(n*.037+j))*(.71+.29*cos(.007*y));
      if(j%14===1){size*=5;dot(x,y,size,size,glow(x,y,size,alpha(P.ridge,.24*a),alpha(P.ridge,0)))}
      else dot(x,y,size,size*.78,alpha(j%6?P.ridge:P.ivory,a),j);
    }
  }
  function perchWood(){
    if(n>91||xl>220)return;
    let jitter=n<50?0:4.1*sin((n-50)*.48)*exp(-(n-50)*.093);
    place(plus(perch,[0,jitter]),0,()=>{
      let shape=paint("M -461 164 Q-359 118 -283 88 L -273 78 L-246 79 Q -186 43 -125 32 L-61 13 Q -31 4 -15 6 L-6 0 L17 1 Q30 -6 52 -4 L79 -14 L96 -12 L110 -20 L106 -11 L117 -14 L111 -5 L118 -6 L107 1 L113 2 L88 14 L62 17 L43 27 L3 32 C-75 62 -103 87 -169 118 L-169 127 L-204 140 L-255 181 L-400 274 Z",grad(-141,28,-115,113,"#387674","#164451","#0C2E39","#031824"));
      clip(shape,()=>{
        let R=rnd(876);
        for(let i=0;i<190;i++){
          let x=158-R()*520,y=5-x*.375+R()*65,r=7+R()**2*125;
          nib([x,y],[x-r*.49,y+.1*r+8*R()],[x-r,y+.39*r+R()*8],.6+R()**3*9,alpha(i%4?"#011924":"#749A85",R()*.48+.15));
        }
      });
      stroke("M-300 92 Q -168 40 -121 34 L-59 14 Q -40 6 -15 6 L-6 1 L17 2 Q30 -5 52 -3 L79 -13 L96 -11 L110 -19",alpha("#9BBA93",.62),1.25);
      nib([112,-14],[33,23],[-18,23],8,"#081E2A");
      nib([-141,36],[-120,69],[-155,108],4,"#031B23");
      place([-89,47],-.4,()=>{
        for(let i=0;i<4;i++)dot(0,0,15-i*3,6-i*1.2,null,0,alpha(i%2?P.ink:"#6A8976",.49),1.12);
      });
      let R=rnd(128);
      for(let i=0;i<127;i++){
        const x=-178+R()*241;let y=1-.22*x+2.4*sin(.12*x)+R()*10;
        if(x>-38&&x<35)continue;
        dot(x,y,1+R()*6,.8+R()*2.5,alpha(i%4?"#54906C":"#B3C584",R()*.51+.27),R()-.76)
      }
      // A broken twig, a live shoot and three hanging drops.
      paint("M-147 55 Q -72 76 -12 71 L-5 69 L-7 73 L21 79 L31 88 L-10 78 Q-61 84 -127 86 Z","#092A34");
      nib([-129,61],[-71,78],[-6,74],3,"#417073");
      paint("M46 16 C111 17 101 48 148 53 Q132 54 116 45 C93 34 91 23 43 22 Z","#0A2732");
      for(let i=0;i<3;i++){
        let p=[[109,1],[145,53],[29,88]][i],pull=i===1?smooth(9,21,n):0,
            weep=i===1&&n>=22,dt=n-22;
        if(weep){
          drip(plus(p,[.35+.16*dt,10+dt*dt*.71]),3.85,1.6,1.05+.19*sin(dt*.69),.91);
          if(dt>1)drip(plus(p,[.25,5+(dt-1)**2*.61]),1.31,1.57,1.26,.88)
        }
        drip(plus(p,[.3,weep?1+smooth(23,49,n)*3:4.22+pull*3.38]),weep?.76+smooth(22,49,n)*1.67:2.93+.84*pull,1.56,1.31+pull*(weep?0:.32),.91)
      }
      let end=[-151+sin(n*.05)*3,169];
      bow([-81,70],[-105,135],end,"#092D38",2.4);
      for(let i=0;i<9;i++){
        const a=quad([-81,70],[-105,135],end,(i+1)/10),ang=(i%2?2.59:.88)+sin(n*.04+i)*.09;
        leaf(a,plus(a,polar(ang,58+R()*46)),i%2?15:-18,12+R()*14,grad(...a,...plus(a,[0,70]),"#0D5252","#14675E"),alpha(P.ridge,.45))
      }
    })
  }


  // The feather is a paired vane. Its rachis bends with the wrist, not with the screen.
  function vane(A,E,wd,bowing,lo,hi,seam,seed,print,barbs=6,shape=.8) {
    const V=minus(E,A),side=normal(norm(V)),S=rnd(seed);
    if(hypot(...V)<1)return;
    const M=plus(blend(A,E,.52),mul(side,bowing)),
          at=t=>quad(A,M,E,t),
          edge=(t,d)=>plus(at(t),mul(side,wd*d)),
          q=edge(.16,-.87),r=edge(.82,-shape),s=edge(.85,shape*1.03),u=edge(.14,1.03);
    // interrupted outer point and translucent reverse vane
    let v=new Path2D();v.moveTo(...A);
    v.bezierCurveTo(...q,...r,...edge(.989,-.065));
    v.quadraticCurveTo(...edge(1.018,.005),...edge(.995,.095));
    v.bezierCurveTo(...s,...u,...A);
    paint(v,grad(...A,...E,lo,hi,mix(lo,hi,.52)),seam,.66);
    let half=new Path2D();half.moveTo(...A);half.bezierCurveTo(...q,...r,...E);half.quadraticCurveTo(...M,...A);
    paint(half,alpha("#000E26",.28));
    if(barbs>1){
      clip(v,()=>{
        for(let j=0;j<barbs;j++){
          let t=.21+.68*(j+S()*.4)/barbs,span=.065+.13*S(),k=j%2?-1:1;
          let c=j%5===3?P.ivory:(j%3===2?"#041F39":P.ridge);
          nib(at(t),edge(t+span*.66,k*.53),edge(t+span,k),.54+S()*1.32,alpha(c,(.15+.32*S())*print))
        }
      })
    }
    if(print>.01){
      nib(A,M,E,.55+wd*.048,alpha("#81D7C6",print*.69));
      const tang=atan2(V[1],V[0]);
      if(seed%3){
        let H=edge(.81,-.28);
        dot(...H,wd*(.22+.21*S()),wd*.108,alpha(P.ridge,.68*print),tang+.43)
      }
    }
    return v
  }
  function tailFans(){
    const R=rnd(261);
    place([-114,-3],B.tail,()=>{
      for(let i=0;i<8;i++){
        let k=i-3.5,a=k*(.059+.128*B.spread);
        let p=polar(a,-(112-8*abs(k)+3*R()));p[1]+=3;
        vane([3,-k*3.97],p,14+2*R(),-5+R()*10,"#066973",i%2?"#074761":"#125978","#05273C",i+504,.85,9,1.02)
      }
    })
  }
  // Positive sweep lifts the wing. The outer primaries trail the wrist on a reversal.
  function wing(far) {
    const side=far?-1:1,weather=smooth(189,222,n),fold=B.open;
    if(far&&fold<.09)return;
    const joint=far?[26,-43]:[31,-33];
    const outline={
      rest:[[0,-204,5],[.17,-197,23],[.43,-169,51],[.75,-114,75],[1,-59,76]],
      high:[[0,-108,-313],[.13,-145,-329],[.29,-204,-292],[.52,-253,-211],[.73,-225,-119],[1,-126,-9]],
      mid:[[0,-314,-71],[.15,-323,-60],[.32,-312,-38],[.59,-257,-8],[.82,-186,11],[1,-110,23]],
      low:[[0,-104,272],[.16,-163,277],[.36,-222,248],[.63,-228,170],[.82,-186,104],[1,-104,42]]
    };
    function coords(u,mode,b) {
      let pt=pointOn(outline[mode],u);
      if(far){
        if(mode==="high"){pt[0]+=233*(1-u*.99);pt[1]-=19*(1-u)}
        if(mode==="low"){pt[0]+=150*(1-u*.72);pt[1]-=35*u}
        if(mode==="mid"){pt[0]+=23*(1-u);pt[1]-=64*(1-u*.5)}
      }
      return pt
    }
    function field(u){
      let lag=(1-u)*1.47+(far?.77:0),s=curve(poses,n-lag,6),k=clamp(curve(poses,n-lag*.56,5)*(far?1.02:1));
      let hi=coords(u,s>0?"high":"low"),aa=coords(u,"mid"),low=coords(u,"rest");
      let tip=blend(aa,hi,abs(s));
      // A leading bent wrist distinguishes updraft and power stroke.
      // One wrist per wing. Its zero crossing is shared by all feathers even when the tips lag.
      let wrist=blend([-127,-21],[B.stroke>0?(far?31:-24):(far?37:-36),B.stroke>0?-138:106],abs(B.stroke));
      if(far)wrist[1]-=26;
      let arm=quad(wrist,[-78,-49*B.stroke],[-29,16],u);
      let root=blend(quad([-74,-23],[-49,10],[-6,22],u),arm,k);
      return [root,blend(low,tip,k)]
    }
    const nodes=Array.from({length:37},(_,i)=>field(i/36));
    function at(u,r){
      let d=clamp(u)*35.999,j=floor(d),[A,Q]=nodes[j],[M,Z]=nodes[j+1];
      let b=blend(A,M,d-j),v=blend(Q,Z,d-j);
      let e=blend(b,v,r);
      e[0]-=sin(u*PI)*r*(1-r)*37;
      e[1]+=r*(1-r)*15*B.stroke;
      return e
    }
    place(joint,0,()=>{
      let R=rnd(far?926:39),
        under=far?"#052E4A":"#071F39",
        vaneBase=far?"#0E5D72":"#125781",
        V=at(.5,1),L=at(0,.1),Q=at(1,.21),h=new Path2D();
      h.moveTo(4,17);h.quadraticCurveTo(29,-23,L[0],L[1]);
      for(let j=0;j<=25;j++)h.lineTo(...at(j/25,.74));
      h.lineTo(...Q);h.quadraticCurveTo(-6,42,4,17);h.closePath();
      paint(h,grad(3,0,...V,under,vaneBase,"#041D32"));
      // Hand and arm feathers. The roots share a moving surface, the tips remain separate.
      for(let row=0;row<3;row++){
        const N=[18,15,13][row],long=row===0;
        for(let j=N-1;j>=0;j--){
          let u=(j+(row*.74))/(N-1+row*.74),b=(row===0?1:row===1?.635:.35)+.019*(R()-.5),
              A=at(u,long?0:row===1?-.145:-.22),E=at(u,b),
              W=hypot(...minus(at(u+.5/N,b),at(u-.5/N,b))),
              wd=clamp(W*1.06+5,(long?12:11)+(1-u)*2,long?29:25);
          let hi=mix(long?"#0F4A70":row===1?"#0C6186":"#128AA3",long?"#148CA1":row===1?"#159DB8":"#35DED1",R()*.94),
            low=mix("#031D37",vaneBase,.24+R()*.47),curveDir=-4-8*fold*B.stroke;
          if(far){hi=mix(hi,"#153E57",.53);low=mix(low,"#033342",.24)}
          vane(A,E,wd,curveDir,low,hi,alpha("#03192F",far?.37:.71),315+row*29+j,(far?.53:.81)+R()*.17,long?11:5,long?.81:1.1)
        }
      }
      // Shoulder plate and staggered rows of small round turquoise covert feathers.
      let q=new Path2D();q.moveTo(11,20);q.bezierCurveTo(27,2,13,-31,...at(0,-.15));
      for(let i=0;i<=24;i++)q.lineTo(...at(i/24,.25));
      q.quadraticCurveTo(-8,45,11,20);
      paint(q,grad(26,7,...at(.36,.34),far?"#0C485D":"#058D9D","#0D718D","#0A4265"));
      const shoulder=[11,3];
      for(let m=0;m<4;m++){
        let count=11-m*2;
        for(let j=count-1;j>=0;j--){
          let u=clamp((j+.26*(m%2)+.46)/(count-.22)),t=1-m*.225,dist=at(u,.31);
          let E=blend(shoulder,dist,t),A=blend(shoulder,dist,max(0,t-.54));
          let width=clamp(hypot(...minus(at(u-.05,.32),at(u+.05,.32)))*1.14,11,22);
          let hi=mix(far?"#09647B":"#0A7991",far?"#2AA4AC":"#26BEBD",.18+.8*R());
          vane(A,E,width,2,"#074F73",hi,alpha("#083F61",.82),543+13*m+j,far?.49:.88,2,1.34);
          if(j%3||m<3){
            let k=blend(A,E,.79),a=atan2(E[1]-A[1],E[0]-A[0]);
            dot(...k,1+R()*.92,width*(.11+.10*R()),alpha(R()>.65?P.ivory:P.jade,far?.45:.89),a-.28)
          }
        }
      }
      f.signature(()=>{
        // Broad side first. The tips acquire a broken ivory edge as they emerge.
        let tip=at(0,1);
        let ctrl=blend(L,[19,-31],.21);
        nib([9,-12],ctrl,L,3.3,alpha("#70F2D6",far?.58:.91));
        const tip1=at(.059,.98);
        bow(L,blend(L,tip,.66),tip,alpha(P.ridge,far?.29:.66),1.03);
        nib(L,blend(L,tip1,.69),tip1,1.67,alpha(P.ridge,far?.28:.43));
        // Wisps of water-colour left by the capillary pull at each shaft.
        let glint=rnd(3266);
        for(let j=0;j<18;j++){
          let u=j/17,E=at(u,.95),A=at(u,.41),T=norm(minus(E,A)),N=normal(T);
          let m=glint()*6;
          for(let k=0;k<3;k++){
            let p=plus(blend(A,E,.11+glint()*.6),mul(N,m-glint()*10));
            let q=plus(p,mul(T,3+glint()*13));
            nib(p,plus(blend(p,q,.35),mul(N,2)),q,.66+.93*glint(),alpha(k===1?P.ivory:P.ridge,far?.27:.39))
          }
        }
        for(let i=0;i<43;i++){
          let u=i/43,t=.24+R()*.6;
          let p=at(u,t),b=at(u,t+.12);
          if(i%3)bow(p,blend(p,b,.6),b,alpha(P.ridge,.17+R()*.21),.51+R()*.62)
        }
        if(weather>0)for(let j=0;j<17;j++){
          let p=at(j/17,.96),q=at(j/17,.71);
          if(j%4===1||j<5)drip(p,1.34+R()*2.3,atan2(p[1]-q[1],p[0]-q[0]),1.1,weather*(.85-.51*smooth(206,249,n)));
          if(j%3===0)nib(q,blend(q,p,.58),p,1.32,alpha(P.ivory,weather*.78))
        }
      })
    })
  }


  function body(){
    let air=sin(n*.197)*(1-smooth(41,53,n)),h;
    place([0,0],0,()=>{
      h=paint("M-173 -19 C-122 -25 -108 -77 -14 -75 C23 -81 42 -102 88 -88 C124 -80 132 -38 115 5 C101 47 76 74 11 74 Q -53 72 -108 36 L-154 26 L-130 15 L-174 5 Z",
        grad(-18,-76,19,77,"#03485E","#006F7D","#7D4829","#BF5424","#F1983E"));
      clip(h,()=>{
        paint("M-148 22 Q-105 0 -77 -1 C-36 8 -10 -50 29 -45 Q84 -40 119 -65 L175 -18 L135 86 L52 89 Q-82 59 -148 22",
          grad(-28,8,101,63,"#8E3820","#D96729","#F49736","#FFCB70","#FFE6AA"));
        paint("M-170 -12 Q-103 -17 -68 -62 L55 -103 L99 -46 Q-9 -8 -19 9 Q -52 13 -104 28 L-145 22 Z",
          grad(-40,-70,-34,21,"#34E4CE","#0099A9","#0473A2","#073E67","#052D48"));
        let R=rnd(895);
        for(let j=0;j<660;j++){
          let x=-167+R()*309,y=-86+R()*168,top=y<-19||x<-66&&y<14,
              a=2.93-.5*sin(x*.017)+R()*.39,l=5+R()**2*24,
              b=top?(j%4?P.ridge:P.cobalt):(j%3?"#993420":P.ivory);
          nib([x,y],plus([x,y+1.4],polar(a,l*.5)),plus([x,y],polar(a,l)),.45+R()*1.95,alpha(b,R()*.44))
        }
        let flank=paint("M26 -36 Q 74 -4 125 -64 Q150 4 93 39 Q80 39 73 34 L63 36 Q54 24 34 25 L40 18 Q22 10 6 12 L17 7 L1 1 Z",
          grad(58,-14,73,38,"#A07B55","#FFE3A5",P.cream,"#FFDEA0"));
        f.signature(()=>{
          // Inside the broad belly swath, translucent copper ribs end in crisp cream points.
          for(let j=0;j<18;j++){
            let u=j/18,x=-83+186*u,y=43+sin(u*PI)*24;
            nib([x+19,y-26],[x+10,y-7],[x-19,y],2+R()*6,alpha(P.ivory,.21+R()*.31))
          }
          paint("M -128 24 Q -28 55 30 57 Q 55 55 96 38 Q 39 94 -59 63 Z",alpha(P.ivory,.34));
          stroke("M-155 23 Q-57 35 -10 63 Q71 76 108 19",alpha(P.ivory,.7),1.4);
          stroke("M-146 19 Q -80 32 -65 41 M-55 45 Q-30 49 11 60 M40 58 Q81 54 109 7",alpha("#FFEEBA",.71),.68);
          for(let j=0;j<70;j++){
            let u=R(),q=quad([-59,45],[30,89],[103,19],u);
            dot(q[0],q[1]+(R()-.5)*12,R()**2*1.6+.24,.29+R()*.62,alpha(P.ivory,.79),-.23)
          }
        })
      });
      stroke("M-172 -19 Q -125 -31 -101 -51 M-96 -55 Q -56 -78 -10 -74",alpha("#56E7DA",.95),1.41);
      // Little loose filaments at the rump, always trailing the tail.
      let R=rnd(1001);
      for(let j=0;j<41;j++){
        let t=R(),p=quad([-124,28],[-47,58],[22,73],t);
        nib(plus(p,[7,-9]),plus(p,[-6,0]),plus(p,[-10-R()*14,-4+R()*9]),1+R()**2*3.2,alpha(j%3?"#EE9D46":P.ivory,.69))
      }
    },1,1+air*.019)
  }
  function toes(front) {
    let t=smooth(49,61,n),hip=plus(B.O,rot([front?-45:-28,54],B.a)),foot=blend(plus(perch,front?[14,0]:[-11,3]),
      plus(B.O,rot([front?-117:-107,front?43:36],B.a)),t);
    let ankle=plus(blend(hip,foot,.55),rot([-13,6*sin(t*PI)],B.a));
    let col=front?"#D76431":"#9B3D28";
    stroke([hip,ankle,foot],"#552125",8);
    stroke([hip,ankle,foot],col,5.2);
    stroke([plus(ankle,[0,-2]),plus(foot,[0,-2])],"#FFC061",1.06);
    place(foot,t*(B.a+PI),()=>{
      for(let j=0;j<3;j++){
        let X=(j===0?-13:j===1?14:21),v=j===1?-4:0;
        let q=new Path2D();q.moveTo(-3,v);q.quadraticCurveTo(X*.73,-7+v,X,5+v);
        stroke(q,"#572825",4.8);stroke(q,col,3.37);
        bow([X,5+v],[X+2,8+v],[X*.84,11+v],"#322B28",1.96);
        dot(X*.51,-2+v,2.5,1.3,"#F8A75C")
      }
    },front?1:.86,lerp(1,.62,t))
  }

  function plumage(){
    const R=rnd(767);
    let sh=paint("M-62 -38 L-85 -38 Q-79 -46 -61 -51 L-71 -54 Q-49 -68 -28 -69 L-39 -72 Q-2 -81 36 -64 C65 -53 77 -22 76 6 Q77 37 48 49 Q21 62 -13 59 L-61 47 L-85 37 L-73 29 L-98 22 L-88 13 L-94 6 L-81 -3 L-95 -9 L-76 -20 L-91 -23 Z",
      grad(0,-79,0,61,"#0C93A5","#03334C","#062D43","#074C57","#B87943","#F8CC85"));
    clip(sh,()=>{
      let crown=paint("M-107 -53 L-52 -95 L44 -90 Q85 -55 78 -14 Q60 -20 46 -18 C-4 -27 -50 2 -103 4 Z",
        grad(-59,-64,8,-18,"#51E0D3","#0AAEB6","#086A97","#063255"));
      // Short, imbricated crown marks follow the curve above the eye.
      clip(crown,()=>{
        for(let row=0;row<8;row++){
          let count=16+row;
          for(let i=0;i<count;i++){
            let u=(i+R()*.28+(row%2)*.4)/count,x=-103+186*u,
                y=-81+row*8.38+pow((x+9)*.011,2)*36+1.4*R(),
                a=.0098*(x+11)-.17,dx=6+R()*7;
            place([x,y],a,()=>{
              nib([dx,-4],[.4,3],[-dx,4],6.8,alpha("#02283D",.55+.23*R()));
              nib([dx*.74,-3.1],[1,-3.7],[-dx*.34,.72],2.4+R()*2.56,
                mix("#32E5D4","#1396BF",R()*.82));
              if(i%4===0)dot(3,-3.36,2.1,.68,alpha(P.cream,.79),-.34)
            })
          }
        }
        for(let i=0;i<187;i++){
          let x=R()*182-99,y=R()*77-77;
          nib([x,y],[x-5,y+.6],[x-15,y+5],.3+R()*.66,alpha(i%4?P.ink:P.ridge,.55))
        }
      });
      // Pale ear patch and throat, divided by the dark malar stripe.
      paint("M-55 38 Q-1 44 35 21 L73 9 L81 51 L18 76 L-56 73 Z",
        grad(40,20,40,61,"#EBBD7D",P.ivory,P.cream));
      paint("M-105 14 Q-67 8 -55 1 L-23 23 Q-55 46 -84 43 L-102 32 Z",grad(-64,5,-62,40,"#98BDA9","#FFE8A9",P.cream));
      paint("M-76 -9 Q-46 -24 8 -20 Q51 -26 77 -12 L77 14 Q62 24 37 27 Q -6 47 -65 51 L-50 40 L-22 25 Q-54 24 -71 6 Z",grad(0,-22,2,47,"#083550","#011520","#043E55","#006D7F"));
      paint("M-65 -6 L-27 -11 Q-1 -11 16 2 Q7 24 -37 31 L-29 24 L-47 26 L-41 20 L-57 21 L-51 16 L-65 13 L-59 4 L-77 2 Z",
        grad(-65,5,7,15,"#C95727","#F18A31","#FFB949","#C75222"));
      paint("M36 -16 Q61 -35 75 -24 L68 -13 Q51 -12 36 -6 Z",grad(37,-11,72,-24,"#D97025","#FFB746","#FFDA78"));
      for(let i=0;i<280;i++){
        let x=R()*91-72,y=R()*44-10;
        nib([x,y],[x-8,y+3],[x-R()*14-9,y+5+R()*7],.49+R()*.96,alpha(i%4===1?"#863222":P.ivory,.26*R()+.063))
      }
      for(let i=0;i<51;i++){
        let x=R()*114-54,y=R()*9+33-x*.19;
        nib([x+3,y],[x-5,y+5],[x-R()*14-7,y+6+R()*5],1+R()*2.2,alpha(i%3?P.ridge:P.ink,.43+.3*R()))
      }
      for(let i=0;i<100;i++){
        let x=R()*92-22,y=R()*24+39-x*.19;
        nib([x+5,y-4],[x-3,y+5],[x-R()*13-7,y+7],.4+R(),alpha("#E9A45A",R()*.36))
      }
    });
    stroke("M-66 -54 Q-46 -69 -25 -68 M-27 -72 Q15 -81 50 -56 Q67 -43 72 -26",alpha(P.ridge,.89),1.7);
    for(let i=0;i<24;i++){
      let x=R()*86-46,y=-70+.0062*x*x+R()*9;
      nib([x+10,y+4],[x-6,y-4],[x-19,y+1],1.1+R()*2.2,alpha(i%4?P.ridge:P.ivory,.82))
    }
    // Jet-black eye, gold limbus and a moving nictitating membrane.
    place([28,-6.3],0,()=>{
      let lid=max(1-smooth(0,2.47,abs(n-16)),1-smooth(0,2.3,abs(n-48)),1-smooth(0,2,abs(n-246))),
          film=smooth(89,93,n)*(1-smooth(97,107,n));
      dot(0,0,19,17,"#001421");
      dot(.2,0,15,14,"#001827",-.19,"#93482A",2.3);
      stroke("M-12 10 Q-3 15 7 12 Q 12 10 15 4","#EEB259",1.3);
      dot(0,-1,13.91,12.8,glow(1,-6,16,"#153A3C","#0C1F25","#010E16","#051926"));
      dot(.58,-1.1,9.62,10.4,"#010A13");
      dot(5.2,-6,3.34,2.87,P.cream,-.4);
      dot(-4.37,-8,1.3,1.25,"#AFF4E1");
      dot(-3.2,6.5,2.8,1.01,alpha("#72C6CA",.63),.3);
      if(film>0)dot(0,0,14,13.5,alpha("#84DBD3",.49*film));
      if(lid>0){
        let p=new Path2D();p.ellipse(0,0,16.7,15.2,0,0,TAU);
        clip(p,()=>{
          rect(-18,-20,36,5+lid*16,"#083A49");
          rect(-18,16-16*lid,36,30,"#092D39");
          bow([-19,-15+lid*14],[0,-19+lid*22],[19,-15+lid*14],"#010D18",2.85)
        })
      }
      nib([-18,-11],[-3,-21],[23,-12],1.53,alpha(P.ridge,.75))
    })
  }
  function bill(lower) {
    place([54,5],lower?B.gap*D:0,()=>{
      if(lower){
        paint("M-3 1 Q15 14 90 10 L155 4 L101 2 L32 -3 L1 -1 Z",
          grad(18,9,97,0,"#8D3828","#E38135","#CB502A","#052232"),"#031C29",1.4);
        nib([6,7],[58,14],[114,8],1.9,"#FAAB50")
      }else{
        paint("M-7 -8 Q 3 -14 25 -13 C65 -11 126 -4 161 0 Q 135 3 83 3 L22 4 L-11 3 L-2 -1 Z",
          grad(25,-13,25,4,"#148798","#144A64","#031F33","#041625","#010F20"),"#052132",.85);
        nib([-2,-10],[49,-14],[157,0],2.11,"#6FB8AF");
        stroke("M-4 2 Q38 4 159 0",alpha("#5B999D",.94),.79);
        dot(15,-7.34,7.3,1.37,"#02131E",.03);
        nib([-16,-1],[-3,-3],[25,4],1.74,"#020E1F");
        if(waterAge>2){
          let p=clamp(waterAge/12);
          drip([158,2+.65*sin(n*.22)],1.77,1.55,1.1,p)
        }
      }
    })
  }


  // One unbroken minnow. The body waves pass down a length-preserving spine.
  function minnow(){
    let {p,a}=F;
    if(p[0]>xr+185||p[0]<xl-185||p[1]>yb+185||p[1]<yt-185)return;
    const R=rnd(225),amp=curve([[0,.21],[108,.31],[124,.47],[131,.28],[145,.67],[162,.51],[174,.33],[189,.55],[199,.34],[218,.54],[238,.27],[252,.36],[266,.16],[302,.19]],n),
      phase=n*.366+.47*sin(.068*n),sign=sin(phase);
    let spine=[[0,0]],angles=[];
    for(let j=0;j<145;j++){
      let t=j/144,angle=amp*sin(t*4.8-phase)*t**.78*1.75;
      angles.push(angle);spine.push(plus(spine[j],polar(angle,-1)))
    }
    function at(x,y=0) {
      let index=clamp(-x,0,143.99),j=floor(index);
      if(x>0)return [x,y];
      return plus(blend(spine[j],spine[j+1],index-j),polar(angles[j]+PI/2,y))
    }
    const wh=[[-86,5.1],[-72,6.5],[-41,14.4],[-5,22.36],[19,21],[42,15.2],[58,5],[61,1.4]];
    let rw=x=>curve(wh,x);
    place(p,a,()=>{
      function fin(base,point1,point2,tip,bulge,seed,shade){
        let A=at(...base),Q=at(...point1),V=at(...point2),E=at(...tip);
        let path=new Path2D();path.moveTo(...A);
        path.quadraticCurveTo(...Q,...V);path.quadraticCurveTo(...at(...bulge),...E);path.closePath();
        paint(path,grad(...A,...V,alpha("#6B8180",.81),alpha(shade,.85),alpha(P.ivory,.74)),alpha(P.ivory,.86),.8);
        let R=rnd(seed);
        for(let i=0;i<11;i++){
          let t=i/10,v=quad(V,at(...bulge),E,t);
          nib(blend(A,E,t*.49),blend(Q,at(...bulge),t*.8),v,.72+R(),alpha(i%3?P.ivory:"#B95D37",.7*R()+.24))
        }
        return V
      }
      let t0=fin([-73,5],[-94,-16],[-130,-33],[-108,.8],[-118,-6],63,"#F59D4A"),
          t1=fin([-75,-5],[-97,15],[-128,28],[-108,-2],[-115,4],84,"#F58E42");
      poly([at(-77,-6),at(-112,-8),at(-109,2),at(-114,7),at(-76,6)],grad(-78,0,-112,0,"#98C6A9",alpha("#FFB763",.7)));
      fin([-2,-17],[-13,-36],[-40,-39],[-44,-12],[-35,-25],9,"#72B499");
      fin([-27,16],[-39,24],[-59,26],[-52,8],[-50,18],11,"#F69B3C");
      fin([15,17],[10,32],[-14,38],[1,18],[-3,24],19,"#F69040");
      let top=[],lo=[];
      for(let j=0;j<=84;j++){
        let x=-86+j*147/84;top.push(at(x,-rw(x)));lo.unshift(at(x,rw(x)))
      }
      let fish=poly(top.concat(lo),grad(0,-23,0,23,"#054355","#219399","#88D2B1","#F3DA8F","#FFECC1","#FFFAE2","#B3D6C8"),"#FFF1BA",.9);
      clip(fish,()=>{
        brush(t=>at(-85+t*149,-rw(-85+t*149)*.72),t=>2.6*sin(t*PI),alpha("#00384E",.57));
        for(let i=0;i<22;i++)for(let j=0;j<7;j++){
          let x=-79+5*i+(j%2)*2.36,y=(j-3)*4.41;
          let v=.17+R()*.49;
          if(abs(y)>rw(x)-.6)continue;
          bow(at(x,y-2.7),at(x-4.53,y),at(x,y+2.7),alpha(j>2?"#AC723F":"#064B62",v*.93),.68);
          bow(at(x+1.1,y-2.6),at(x-3.4,y),at(x+1.2,y+2.6),alpha(P.cream,v*1.1),.96)
        }
        brush(t=>at(-83+t*109,1.32-2*sin(PI*t)),t=>.5+.3*sin(t*PI),alpha("#B76735",.76));
        brush(t=>at(-83+t*134,-rw(-83+t*134)*.39),t=>(.6+1.73*sin(PI*t)),alpha(P.cream,.92));
        for(let i=0;i<87;i++){
          let x=R()*132-82;let y=R()*31-15;
          dot(...at(x,y),1.45*R()+.24,.51+R()*.64,alpha(i%4?P.cream:P.copper,R()*.6+.18))
        }
        paint("M31 -19 Q13 1 27 18 Q12 16 14 11 Q8 -5 31 -19",alpha("#07676D",.49));
        paint("M24 -12 Q11 7 29 16 Q20 18 18 16 Q7 5 24 -12","#BD6934");
        stroke("M27 -14 Q13 -2 22 10 Q27 15 32 15","#FFFAE8",1.3);
        dot(39,-4.3,7.05,6.85,"#D19A43",0,P.cream,1.49);
        dot(40,-4.4,5.4,5.5,"#042637");
        dot(42,-6.65,1.68,1.71,P.cream);
        stroke("M47 5 Q53 7 61 2","#5D4640",1.7);
        nib([50,7],[54,11],[61,4],1.61,"#FFF7C7")
      });
      fin([19,5],[10,5],[-3,18],[19,11],[9,21],41,"#F7B354");
      if(waterAge>2)f.signature(()=>{
        let k=smooth(2,13,waterAge);
        drip(t1,2.9,1.54-a,.88+k*.43,k*.9);
        drip(plus(t0,[0,1.21]),1.75,1.58-a,1.13,k);
        for(let j=0;j<5;j++)drip(at(15+j*6,rw(15+j*6)),.68+1.26*R(),PI/2-a,1,k)
      })
    })
  }

  function birdAndPrey(){
    place(B.O,B.a,()=>{
      wing(true);tailFans();
    });
    toes(false);toes(true);
    place(B.O,B.a,()=>{body();wing(false)});
    place(B.head,B.b,()=>{plumage();bill(true)});
    minnow();
    place(B.head,B.b,()=>{bill(false)});
  }


  // Free surface. Ripples travel away from the measured beak, breast and fish contacts.
  function surfaceY(x){
    let y=1.26*sin(x*.031-n*.099)+.87*sin(x*.058+n*.044)+.58*sin(x*.13+n*.047);
    for(let i=0;i<4;i++){
      let [t,q]=events[i],d=n-t;if(d<=0||d>108)continue;
      let a=abs(x-q)-6.84*d,strength=[8,22,12,32][i];
      y-=strength*smooth(0,4,d)*exp(-.032*d)*cos(.054*a)*exp(-((a/84)**2));
    }
    return y
  }
  function litSurface(){
    if(yb<-63||yt>96)return;
    let R=rnd(2345);
    // Silvery broken waterline, intervening transparent slits and lower lip.
    for(let k=0;k<10;k++){
      let y=k<4?-k*3:(k-4)*3.83;
      const at=t=>{let x=xl+(xr-xl)*t;
        return [x,surfaceY(x)+y+(k===0?0:1.3)*sin(x*.067+n*.08+k)]};
      brush(at,t=>k===0?2.36:(.88+.79*sin(t*67+k+n*.068))*(k<4?1:.63),
        alpha(k===0?P.ivory:k%2?P.ridge:P.ink,k===0?.97:.51),250)
    }
    for(let i=0;i<600;i++){
      let x=R()*2750+125+sin(n*.035+i)*9;
      let d=R()**3*27-5*R(),L=R()**2*27+1.3,sw=.24+R()*2.73,op=.18+.66*R();
      if(x<xl-83||x>xr+83)continue;
      let y=surfaceY(x)+d,c=i%6?P.ridge:P.ivory;
      nib([x-L,y],[x,y-1],[x+L,y+1.2],sw,alpha(c,op))
    }
    for(let [time,anchor] of events){
      let d=n-time;if(d<0||d>84)continue;
      for(let i=0;i<5;i++){
        let u=d-i*3.07;if(u<0)continue;
        let a=8+u*6.3,b=4+u*1.18,q=exp(-u*.037);
        let at=t=>[anchor+a*cos(t*PI*1.96+.03),-5-b*.44*sin(t*PI*1.96+.03)];
        brush(at,t=>(.01+abs(sin(t*PI*4)))*(2.35-.19*i)*q,alpha(i%3?P.ridge:P.ivory,.84*q),73)
      }
    }
  }
  function bubble(p,r,k){
    if(r<.22||k<.04||p[0]>xr+11||p[0]<xl-11||p[1]<3)return;
    let [x,y]=p;
    if(r<1.7)dot(x,y,r*.92,r,alpha(P.ivory,.93*k));
    else{
      dot(x,y,r,r*.87,alpha(P.wash,.38*k),.28,alpha(P.ridge,.75*k),.73);
      dot(x-r*.31,y-r*.46,r*.46,r*.229,alpha(P.cream,.92*k),-.44);
      dot(x+r*.39,y+r*.53,r*.26,r*.163,alpha(P.ivory,.72*k),-.38);
    }
  }
  function wake(){
    if(yt>824||yb<0||n<enter||n>231)return;
    let R=rnd(7552);
    // The air column starts on the beak and contracts after the shoulder passes.
    for(let s of [-1,1]){
      let end=min(124,n),duration=end-enter;
      if(duration<.1)continue;
      let side=e=>{
        let j=enter+e*duration,S=state(j),d=n-j;
        return plus(S.tip,[s*(15*sin(e*PI)+15+min(72,d)*1.36)+sin(e*12+s)*8,-d*1.11])
      };
      let kst=1-smooth(104,142,n);
      if(kst>0) {
        brush(side,u=>1+13*sin(u*PI)**2,alpha("#BAF7C9",kst*.17),29);
        brush(side,u=>.38+1.11*sin(u*PI),alpha(P.ridge,kst*.66),32);
      }
    }
    // The tiny trapped bubbles are born on sampled parts of the plumage.
    for(let j=0;j<910;j++){
      let born=enter+R()*118,d=n-born,idx=R(),r=.31+R()**3*5.3,
          life=19+R()*54,seed=R(),q=R(),vx=(R()-.46)*3.4,vy=R();
      if(d<=0||d>life)continue;
      let u=state(born),p=idx<.37?u.tip:plus(u.O,rot([-165+q*248,(seed<.5?-1:1)*(52+vy*16)],u.a));
      if(p[1]<-6)continue;
      let x=p[0]+vx*min(d,24)+sin(d*.2+idx*8)*6+21*(1-exp(-d*.12)),
        y=p[1]+(born<132?1:-1)*vy*17*(1-exp(-d*.18))-d*(.5+r*.49);
      bubble([x,y],r*min(1,d*.41),(.88+.12*cos(n*.13+idx*9))*(1-smooth(life*.37,life,d)))
    }
    for(let j=0;j<165;j++){
      let y=R()*200,x=R()*2-1,d=n-enter,age=d-(y*.072+R()*4);
      let br=.3+R()**3*3.9;
      if(age<0||age>65)continue;
      bubble([x0+x*(16+age*2+y*.21)+y*.12,22+y-age*2.37],br,(1-smooth(17,57,d))*.93)
    }
  }
  function waterVeil(){
    if(yb<0)return;
    let H=max(-10,yt-1);
    rect(xl, max(0,H),xr-xl,yb+45,grad(0,.1,0,625,alpha("#21969B",.13),alpha("#0F808C",.23),alpha("#084D65",.08)));
    // A narrow band of transmitted moving caustics follows the underside of the ripple.
    if(yt<220){
      let R=rnd(315);
      for(let j=0;j<43;j++){
        let x=R()*1700+354+sin(n*.08+j)*3;
        let v=47+R()*170,s=R()*64,k0=R()*.17+.02;
        nib([x-s,0],[x+10,v*.23],[x-66,v],R()*25,alpha("#ACFFE1",k0))
      }
    }
  }
  // A sheet has a translucent core, pierced windows, dense lips, then separate drops.
  function splash(front) {
    if(yt>164||yb<-682)return;
    for(let event=0;event<4;event++){
      const [birth,origin]=events[event],dt=n-birth,exit=event>1,heavy=event%2===1,
        speed=heavy?(exit?1.26:.91):(exit?.82:.62),len=heavy?(exit?47:32):(exit?37:25),
        gravity=exit?.82:1.17,amount=exit?stamped:.79*clamp((n-enter)/9),
        seed=3489+event*17+(front?213:0);
      if(dt<-.1||dt>83)continue;
      let R=rnd(seed);
      for(let s of [-1,1]){
        // The rear curtain is longer where it is dragged after the ascending body.
        const trailing=exit?s<0:s>0;
        let size=speed*(trailing?1.12:.87)*(front?.74:1);
        let count=heavy&&!front?8:5;
        for(let j=0;j<count;j++){
          let u=j/(count-1),delay=R()*3.7+u*2.5,
              d=dt-delay,life=len*(.64+R()*.36),t=d/life,
              reach=(44+u*176+R()*67)*size,
              greatH=(29+pow(1-u,.73)*(79+R()*142))*size*(front?.64:1),
              weight=.48+.51*R(), thickness=(7+R()*25)*size;
          if(t<=0||t>=1)continue;
          let h=greatH*4*t*(1-t),dist=reach*pow(t,.77),bottom=origin+s*(3+1.47*d);
          const at=v=>[bottom+s*(dist*(.14+.86*v)+(.66-v)*sin(PI*v)*dist*.32+3*sin(PI*v*3+u*5)),
                        -h*(v**1.21+sin(PI*v)*.22)+surfaceY(bottom)*(1-v)];
          const radius=v=>thickness*(1-v**.39)*pow(sin(PI*t),.64)*(1+.13*sin(9*v+u*4))+.13;
          let sheet=brush(at,v=>radius(v)*1.8,grad(...at(0),...at(1),alpha("#087E86",weight*.9),alpha("#61DED1",weight*.55),alpha("#B6F5DB",.23)),20);
          let end=at(1),angle=atan2(end[1]-at(.93)[1],end[0]-at(.93)[0]);
          // Slits are tinted by the dark side of the transparent sheet.
          clip(sheet,()=>{
            for(let k=0;k<4;k++){
              let v=.19+k*.14,r=radius(v),p=plus(at(v),[s*r*(k%2?-.73:.81),0]);
              dot(...p,r*(k%2?.74:1.3),r*.39,alpha("#03505B",.33),angle,alpha(P.ridge,.57),.55)
            }
          });
          brush(v=>plus(at(v),[-s*radius(v)*.89,0]),v=>.27+1.4*(1-v),alpha(P.ridge,.62),14);
          f.signature(()=>{
            // Do not turn the whole sheet white: white sits only on stretched filaments.
            let op=amount*(.66+.34*weight)*(1-smooth(.53,1,t));
            brush(v=>plus(at(v),[s*radius(v)*.94,0]),v=>.39+(1-v)*thickness*.25,alpha(P.ivory,op),20);
            brush(v=>plus(at(v),[-s*radius(v)*.73,0]),v=>.2+.78*sin(v*PI),alpha(P.cream,op*.86),17);
            drip(end,(1.2+thickness*.116)*pow(sin(PI*t),.43),angle,1.26,op);
            for(let k=0;k<7;k++){
              let a=k/7,r=radius(a),u0=at(a);
              dot(u0[0]+s*r*(k%2?.31:1.19),u0[1]+1.1,r*.14+.42,r*.08+.29,alpha(P.ivory,op*.86),angle)
            }
          })
        }
      }
      // The droplets decouple from the film and follow a flight parabola.
      R=rnd(seed+174);
      const count=heavy?(front?121:274):(front?73:136);
      for(let j=0;j<count;j++){
        let s=R()>.48?1:-1,k=R(),delay=(heavy?10:7)*R(),d=dt-delay,
            vx=(1.3+k*13)*s*(.61+R()*.81)*speed,
            vy=-((1-k*.57)*(7+R()*17))*speed*(front?.68:1),
            r=(.49+R()**3*5.41)*speed*(front?.98:.87),
            x=origin+(R()-.5)*34+vx*d,y=vy*d+gravity*d*d*.5;
        let shade=.61+.39*R();
        if(d<0||y>3||x<xl-17||x>xr+17||y<yt-12)continue;
        let ang=atan2(vy+d*gravity,vx),l=1+clamp((hypot(vy+d*gravity,vx)-4)*.09,0,1.9);
        let a=clamp(d*.66)*shade;
        drip([x,y],r,ang,l,a*.85,P.ridge);
        f.signature(()=>{
          if(j%3!==2){
            let p=plus([x,y],polar(ang-.42,r*.35));
            dot(...p,max(.46,r*.58)*l,max(.41,r*.39),alpha(P.cream,a*amount),ang)
          }
        })
      }
      if(!front||dt>len)continue;
      // White foam is thickest along the actual joining line.
      R=rnd(seed+305);
      let strength=smooth(0,4,dt)*(1-smooth(len*.45,len,dt));
      f.signature(()=>{
        for(let j=0;j<320;j++){
          let X=origin+(R()+R()-1)*(41+dt*4.4),a=R(),
              y=surfaceY(X)+(R()-.66)*29*strength,
              q=R()*2.8+.4;
          dot(X,y,q*(1+R()*3),q*.64,alpha(j%4?P.ivory:"#DAFFE5",strength*(a*.84+.16)*amount),R()-.5)
        }
      })
    }
  }

  // A breaking sheet stretches between its ballistic tips before the necks split.
  // The large spaces inside the arc are clear water; only the rims pick up printing ink.
  function fountains(){
    if(yt>93||yb<-530)return;
    for(let event=0;event<4;event++) {
      const [T,X]=events[event],heavy=event%2===1,up=event>=2,
        time=n-T+(event===2?7.8:0),life=up?(heavy?44:30):(heavy?35:25),
        scale=up?(heavy?1.12:.58):(heavy?.85:.47),a=time/life,
        ox=X+(event===2?-30:0),op=up?stamped:.85;
      if(time<=0||time>life)continue;
      const thrive=sin(PI*a)**.72,wid=(32+262*pow(a,.85))*scale;
      for(let sign of [-1,1]) {
        let R=rnd(928+37*event+141*sign),left=sign<0,shift=R()*6.28,
            big=scale*(left===up?1.34:.95)*(1-a)*a*4;
        function edge(u) {
          const group=sin(10.6*u+shift),lo=.5+.5*cos(u*36+shift),
            spike=pow(lo,3.5)*(.73+.27*cos(17*u+1.1)),
            x=ox+sign*(wid*(.04+.96*u+sin(u*13+shift)*.022)+spike*23*scale*thrive),
            y=-big*((78+28*group+113*spike)*(1-.73*u)+13*sin(PI*u*2))*smooth(0,.17,u)*smooth(1,.85,u);
          return [x,y]
        }
        let border=new Path2D();border.moveTo(ox,1);
        for(let i=0;i<=80;i++)border.lineTo(...edge(i/80));
        border.lineTo(ox+sign*wid,1);border.closePath();
        // Pierced negative stripes are part of the surface itself.
        for(let i=1;i<19;i++){
          let u=i/20,p=edge(u),x=ox+.86*(p[0]-ox),y=p[1]*(.34+.26*R());
          let rx=(.6+R()**2*5.27)*scale,ry=abs(p[1])*(.07+.17*R());
          border.moveTo(x+rx,y);
          border.ellipse(x,y,rx,ry,sign*.47,0,TAU);border.closePath()
        }
        let c=grad(ox,-179*scale,ox,0,alpha("#83FFE4",.06),alpha("#90FBD6",.32*thrive),alpha("#16918E",.68*thrive));
        save(()=>{g.fillStyle=c;g.fill(border,"evenodd")});
        const shade=thrive*.92;
        brush(edge,u=>.68+.89*sin(u*PI),alpha(P.ridge,shade),91);
        f.signature(()=>{
          brush(edge,u=>(.51+1.23*pow(.5+.5*sin(u*42+shift),3))*scale,alpha(P.ivory,op*thrive),96);
          for(let i=0;i<33;i++){
            let u=(i+.5)/33,p=edge(u),q=[ox+(p[0]-ox)*.67,2.4],
              m=plus(blend(q,p,.54),[-sign*(4+abs(p[1])*.082),1.5]);
            nib(q,m,p,(.39+R()**2*3.74)*scale,alpha(P.ivory,thrive*op*(.26+R()*.58)))
          }
        });
        let spr=rnd(877+event*37+sign*13);
        for(let j=0;j<88;j++){
          let k=.06+spr()*.87,p=edge(k),dx=(spr()-.37)*scale*48,dy=spr()*scale*52,
            x=p[0]+sign*dx*thrive,y=p[1]-dy*thrive,rad=(.51+spr()**3*2.86)*scale,ang=atan2(-dy,sign*dx);
          drip([x,y],rad,ang,1.16,thrive*(.57+.38*op),j%4?P.ivory:P.ridge)
        }
      }
    }
  }
  // A near bank skims under the last wingbeats. The heads shed pinpricks of pollen.
  function rushes(){
    if(n<230||yb<-291)return;
    for(let j=0;j<11;j++){
      let R=rnd(561+j*115),x=1930+197*j-(cx-2450)*.33+(R()-.5)*160,
          y=yb+32+67*R()+(1-smooth(230,247,n))*330,high=91+R()*101,phase=R()*TAU;
      if(x<xl-240||x>xr+240)continue;
      for(let k=0;k<8;k++){
        let h=high*(.24+.61*R()),dx=(R()-.56)*265,
            A=[x+(R()-.5)*52,y],E=plus(A,[dx+5*sin(n*.041+phase+k),-h]);
        leaf(A,E,-dx*.39,10+14*R(),grad(...A,...E,"#031A25","#07454A","#137D70"),alpha("#A5C88B",.64),false)
      }
      for(let m=0;m<3;m++){
        let stemHeight=(.7+.46*R())*high,
            A=[x+(R()-.5)*54,y],E=[x-72+R()*154+5*cos(.046*n+phase+m),y-stemHeight],
            M=[(A[0]+E[0])*.5+19,y-stemHeight*.62],
            tang=atan2(E[1]-M[1],E[0]-M[0]);
        bow(A,M,E,"#062C31",2.13);bow(A,plus(M,[.45,0]),E,"#527C5D",.66);
        let tip=plus(E,polar(tang,38+20*R()));
        nib(E,blend(E,tip,.55),tip,11.2,alpha("#04333B",.94));
        for(let q=0;q<62;q++){
          let u=R(),p=blend(E,tip,u),d=polar(tang+(R()-.5)*1.45,(4+R()*9)*(1-u*.57));
          nib(p,plus(p,mul(d,.51)),plus(p,d),.38+1.67*R(),alpha(q%5===1?"#FFD592":"#338073",.45+R()*.54))
        }
        for(let q=0;q<9;q++){
          let p=plus(tip,[-R()*90+sin(n*.035+q)*4,-R()*47+6*cos(q+n*.04)]);
          dot(...p,.43+R()*1.6,.54+R()*.59,alpha(P.ivory,.72),tang)
        }
      }
    }
  }

  function shed(){
    if(n<leave||n>291)return;
    let R=rnd(9443);
    // Water left behind by moving plumage. Velocity comes from adjacent actual poses.
    for(let i=0;i<344;i++){
      let emitted=leave+R()*63,t=n-emitted,k=R(),q=R(),rad=R()**3*3.76+.36,
          acceleration=.77+R()*.42,v0=R()*.62,velocity=(R()-.5)*6;
      if(t<0||t>53)continue;
      const source=S=>k<.23?S.grip:plus(S.O,rot([-156+q*224,(k<.47?-1:1)*(37+q*25)],S.a));
      let p=source(state(emitted)),v=mul(minus(p,source(state(emitted-1))),v0);
      if(p[1]>-4)continue;
      v[0]+=velocity;
      let x=p[0]+v[0]*t,y=p[1]+v[1]*t+.5*acceleration*t*t;
      if(y>0||x<xl-11||x>xr+11||y>yb+18)continue;
      let a=atan2(v[1]+acceleration*t,v[0]);
      drip([x,y],rad,a,1+clamp(t/34)*1.32,.96*(1-smooth(25,48,t)))
    }
  }

  // Composite in depth order. All strata use the same water surface and camera.
  let moon=airHeight>-20?skyWash():[710,238,224];
  save(()=>{
    g.translate(600,600);g.scale(z,z);g.translate(-cx,-cy);
    lake(moon);below();
    if(airHeight>0) {
      if(n<90){
        willow(-315,-1014,1.07,56,-24,true);
        willow(487,-1111,.92,26,81,false)
      }
      if(n>205) {
        willow(2264,-1101,.83,25,33,true)
      }
      perchWood()
    }
    fountains();splash(false);
    birdAndPrey();wake();waterVeil();litSurface();splash(true);shed();
    weeds(true);rushes();
    if(n<91){willow(-472,-1138,.89,36,-1,false);willow(-445,-1030,.91,18,25,false)}
    
  });
  paperFinish()
}

