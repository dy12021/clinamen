// 风过浅汀 · Each wash is attached to a stalk, feather, hillside, or sheet of shallow water.
const Fen=(()=>{
  const {sin,cos,sqrt,abs,exp,pow,min,max,PI,floor,round,hypot}=Math;
  const {alpha:A,gradient:G,line:L,oval:O,stain:S,local:at,tint:T,rand:R,paint:B,poly:poly,
    ribbon:stroke,mix:M,ease:E,clamp:clip,surface,broken,TAU}=C;
  const bell=(t,c,s)=>exp(-((t-c)**2)/(2*s*s));
  const ramp=(a,b,x)=>M(a,b,clip(x));
  function bez(p,t) {
    let u=1-t;
    return [0,1].map(i=>u*u*u*p[0][i]+3*u*u*t*p[1][i]+3*t*t*u*p[2][i]+t*t*t*p[3][i]);
  }
  function paintpaper() {
    return surface(1920,1080,(g)=>{
      const r=R('rice paper'), tex=g.createImageData(1920,1080);
      for(let i=0;i<tex.data.length;i+=4) {
        let n=clip((r()+r()+r()-1.5)*122+128,0,255);
        tex.data[i]=tex.data[i+1]=tex.data[i+2]=n;tex.data[i+3]=255;
      }
      g.putImageData(tex,0,0);
      for(let k=0;k<12500;k++) {
        let x=r()*1920,y=r()*1080,s=r()*r()*25;
        L(g,x,y,x+s,y+s*(r()-.5),r()>.5?'#ddd9bf':'#292828',.22+r()*.8)
      }
    })
  }
  function bloom(g,x,y,r,color,power) {
    const rng=R(x+200*y);
    for(let i=0;i<4;i++)S(g,x,y,r*(1+i*.37),r*(1+i*.27),0,color,power/(i+1));
    for(let i=0;i<30;i++) {
      let a=rng()*TAU, d=(rng()*.09+.96)*r;
      O(g,x+cos(a)*d,y+sin(a)*d,r*.025*rng(),r*.026*rng(),A(color,.38))
    }
  }
  function gum(g,P) {
    g.fillStyle=G(g,0,0,0,591,'#6CA6A2','#B9CABC',[.715,'#FAE8BB'],'#D8D7AA');g.fillRect(0,0,2540,610);
    const r=R('dawn');
    S(g,1374,283,880,479,0,'#FFEEBC',1);
    S(g,1290,330,578,373,0,'#FFDB94',.80);
    for(let i=0;i<660;i++) {
      const x=r()*2520,y=r()**1.6*442;
      S(g,x,y,10+135*r(),3+r()**2*73,-.09+.13*r(),r()<.2?'#77A69A':'#FFF4CF',r()*.15)
    }
    bloom(g,1448,231,94,'#FFCB6A',.62);
    O(g,1448,231,91,91,G(g,0,137,0,323,'#FFF7CC','#FFDF79','#F7A744'));
    O(g,1448,231,91,91,null,0,'#FFEBA8',1.4);
    for(let k=0;k<170;k++){
      let x=r()*2400,y=125+r()*303,u=r()**2*254;
      const y1=y+6*sin(x*.023);
      stroke(g,v=>[x+u*v,y1-6*v+3*sin(v*5+k*.5)],v=>Math.sin(PI*v)*max(1,u*.054),A('#FDF6D1',.06+.32*r()),14)
    }
    // Slender banks of vapour leave the direction of the wind in the sky.
    for (let k=0;k<6;k++){
      let y=284+46*k+r()*30;
      for(let n=0;n<12;n++) {
        let x=2000*r()-100;
        S(g,x,y+11*r(),120+345*r(),3+r()*9,-.023,'#FFF6D5',r()*.45)
      }
    }
  }
  function ridge(g,pts,face,foot,edge,seed,rough,tree) {
    const r=R(seed),w=2540;
    const f=x=>{
      let i=1;while(i<pts.length-1 && x>pts[i][0])i++;
      const a=pts[i-1],b=pts[i],u=clip((x-a[0])/(b[0]-a[0]));
      const soft=M(u,u*u*(3-2*u),.48);
      return M(a[1],b[1],soft)+rough*(8*sin(x*.024+seed)+5*cos(x*.064)+3*sin(x*.157)+1.6*sin(x*.321+seed)+sin(x*1.91))
    };
    const d=new Path2D();d.moveTo(0,600);
    for(let x=0;x<=w;x+=1.8)d.lineTo(x,f(x)+r()*2.6);
    d.lineTo(w,600);d.closePath();B(g,d,G(g,0,min(...pts.map(p=>p[1])),0,566,face,foot),A(edge,.44),1.15);
    C.clip(g,d,()=>{
      for(let i=0;i<3700;i++) {
        let x=r()*w,y=f(x)-5+r()**1.9*179,bright=r()>.43;
        let c=A(bright?edge:face,r()*.19),w0=r()**2*22;
        const angle=.72*sin(x/97)+.6;
        const h=r()**2*136;
        if(i%8===0)S(g,x,y,15+r()*94,6+r()*33,angle-.4,bright?foot:edge,r()*.42);
        else if(i%4===0) {
          const shift=cos(angle)*h;
          stroke(g,t=>[x+t*shift+4*sin(9*t),y+sin(angle)*h*t+2*sin(t*5)],t=>w0*(1-t),c,11)
        }
        else O(g,x,y,w0,r()**2*12,c,angle)
      }
      for(let k=0;k<65;k++)S(g,r()*w,454+r()*105,100+r()*280,3+r()**2*16,-.015,foot,.63);
    });
    if(tree>0)for(let x=0;x<w;x+=.9+3*r()){
      let y=f(x),h=(3+r()**3*tree)*(sin(.017*x)**2*.94+.12),w0=h*(.115+r()*.19);
      if(y>559 || h<2) continue;
      const col=T(face,edge,r());
      L(g,x,y+4,x+.23*w0,y-h,col,.55+r()*1.6);
      for(let k=0;k<5;k++){
        let vr=r();O(g,x+(r()-.5)*w0,y+1-vr*h,w0*(1-vr*.65),h*(.15+r()*.2),A(col,.87),.08)
      }
    }
  }
  function backdrop(g,P) {
    gum(g,P);
    ridge(g,[[0,357],[267,133],[370,208],[507,161],[694,311],[825,240],[1035,365],[1167,322],[1290,412],[1427,373],[1669,455],[1901,296],[2083,316],[2242,205],[2540,350]],
          '#84ABA4','#F8E9BC','#6D9E99',91,.87,0);
    ridge(g,[[0,203],[145,275],[310,225],[530,374],[692,286],[913,415],[983,349],[1171,448],[1260,422],[1380,472],[1502,450],[1620,424],[1680,446],[1870,329],[1910,346],[2045,252],[2270,369],[2540,305]],
          '#518E90','#EFE3BB','#478487',681,.76,5);
    ridge(g,[[0,123],[105,188],[243,269],[348,298],[454,382],[532,358],[690,417],[776,444],[815,435],[940,510],[1158,490],[1375,561],[1526,512],[1740,459],[1833,397],[2077,361],[2140,325],[2370,385],[2540,285]],
          '#23686C','#C2D2B3','#245E6A',22,.68,14);
    S(g,1262,467,490,86,-.04,'#FFEEBC',.68);
    S(g,532,433,540,29,.014,'#E5DDB8',.47);
    ridge(g,[[0,422],[124,410],[226,484],[280,452],[510,486],[606,484],[739,534],[890,541],[975,578],[1304,600],[1470,582],[1730,542],[1796,513],[2155,428],[2234,472],[2460,430],[2540,492]],
          '#1B615F','#72AA96','#15505A',181,.38,22);
    const r=R(87);
    for(let j=0;j<9;j++){
      let x=r()*2510,y=535+r()*21;S(g,x,y,220+r()*280,7+4*r(),-.015,'#EFE7B6',.44);
    }
    g.fillStyle=G(g,0,554,0,1080,'#9AC9A9',[.16,'#499B8C'],[.56,'#146E70'],'#093F4A');g.fillRect(0,554,2540,527);
    // The reflection belongs to the landscape, and is refracted again by the animated sheet.
    for(let y=555;y<1010;y+=2){
      let q=(y-554)/456;
      g.globalAlpha=.42*(1-q)**1.3;
      const x=(r()-.5)*(1+q*34)+sin(y*.37)*q*15;
      g.drawImage(g.canvas,0,max(0,551-(y-555)*.98),2540,2,x,y,2540,2.5)
    }
    g.globalAlpha=1;
    S(g,1448,570,300,286,0,'#FFDA78',.62);
    S(g,1448,628,68,398,0,'#FFDB71',.43);
    for(let j=0;j<7400;j++){
      const x=r()*2540,y=554+525*r()**1.72,q=(y-554)/525;
      const len=(7+q*120)*r()**1.7,h=.38+4*q*r();
      let c=r()<.5?'#FFF9CC':'#103D56';
      if(j%18===0) S(g,x,y,42+220*r(),5+12*r(),.01,c,r()*.126);
      else O(g,x,y,len,h,A(c,.03+r()*.24),.009*sin(x*.02))
    }
    for(let j=0;j<7;j++){
      let start=j%2===0?-100:1760+r()*310,y=553+j*3.4,end=j%2===0?410+r()*760:2580;
      const top=[];
      for(let x=start;x<end;x+=2) {
        let t=(x-start)/(end-start),fact=sin(PI*t);
        const h=max(0,(sin(22*t+j)+2.2)*4+r()*8+(j%3?1.4:6)*sin(6*t))*fact;
        top.push([x,y-h]);
        if(r()>.8)O(g,x,y-h,1+r()*4,2+r()*5,T('#355F5D','#869866',r()))
      }
      poly(g,[[start,y],...top,[end,y]],T('#347C71','#195959',j/7));
      L(g,start,y+1,end,y+1,'#F6E0A3',1.45);
      S(g,(end+start)/2,y+5,(end-start)/2,6,0,'#10545A',.65)
    }
  }
  function flow(g,f,z){
    const P=f.P,t=f.t,cam=z.cam,back=cam*.073;
    const buffer=f.memo('estuary',()=>surface(2540,1080,g=>backdrop(g,P)));
    g.drawImage(buffer,-back,0);
    const r=R('tidal');
    for(let i=0;i<1100;i++){
      let y=554+522*r()**1.8,h=(y-554)/520;
      let x=r()*2280-178-cam*(.074+h*.38)+24*h*t;
      x=((x+160)%2280+2280)%2280-160;
      let a=r()*TAU,v=h*(1.1+r()*.86),phase=a+t*(1.6+v);
      y+=sin(phase)*v*2;
      let length=(3+sin(phase)*2.3)*(1+r()**2*32)*(.21+h);
      let c=r()>.55?'#AFE4CC':P.shadow;
      O(g,x+v*5*sin(phase),y,length,.35+r()*h*1.74,A(c,.04+.22*(.5+.5*cos(phase))),.012*sin(phase));
    }
    const sunX=1448-back;
    for(let n=0;n<372;n++){
      let e=r(),w=17+e*266,x=sunX+(r()+r()-1)*w;
      let phase=r()*TAU+t*(2.2+2*r()),y=554+e*489+2.8*e*sin(phase);
      let width=(.27+r())*(1+.71*sin(phase))*(4+e*25);
      O(g,x+7*cos(phase),y,width,.55+e*2+r(),A(n%3?P.glow:P.amber,.17+.68*(.5+.5*cos(phase))),-.015)
    }
  }

  function field(g,P){
    const rng=R('ripened');
    let c=G(g,0,520,0,910,'#D7AC56','#9C944C',P.deep,P.shadow);
    B(g,'M0 563 Q428 578 690 673 Q1010 739 1100 773 L0 871Z',c);
    // Small flecks concentrate along the lit lip of the terrace.
    for(let i=0;i<3600;i++){
      let x=rng()*1084, q=x/1084, y=579+196*q**1.75+rng()*144*(1-q),h=8+rng()*58*(1-q*.83);
      let color=T(P.deep,P.ochre,rng()*.9);
      L(g,x-10,y+6,x,y-h,color,1+rng()*2);
      if(i%3)O(g,x+4,y-h,3+rng()*10,1+rng()*4,T(P.amber,P.reed,rng()),.88);
      if(i%7===0)O(g,x,y+6,48*rng(),1+3*rng(),A(P.shadow,.62))
    }
    for(let i=0;i<650;i++){
      let x=rng()*1340-140,y=778+rng()*(114-.047*x);
      O(g,x,y,rng()**2*96,1+rng()*3,A(i%4?P.shadow:P.seafoam,.44),.02)
    }
    for(let k=0;k<9;k++){
      let x=rng()*1102;
      S(g,x,790+35*rng(),210,12,0,P.deep,.75);
    }
  }
  function leaf(g,x,y,l,angle,width,tint,P,thin){
    at(g,x,y,angle,1,1,()=>{
      const line=t=>[t*l,-l*.146*sin(t*PI)+.054*l*t*t];
      stroke(g,line,v=>width*pow(sin(v*PI),.74),tint,12);
      if(thin)return;
      stroke(g,line,v=>width*.078*(1-v),A(P.glow,.6),11)
    });
  }
  function panicle(g,f,seed,h,weight,wind,glaze,small,level){
    const P=f.P,t=f.t;
    const r=R(seed);
    let x0=h*((r()-.49)*.42),bow=(.3+.31*r())*h;
    let arc=(.082+.19*r())*h;
    const m=wind*(.28+r()*.34);
    const top=[x0+bow*(.3+m),-h*(1-.25*m)];
    const handle=[x0*.52+h*m*.19,-.88*h*(1-m*.12)];
    const pos=t=>bez([[0,0],[x0*.18,-.36*h],handle,top],t);
    const l0=weight*(.7+.37*r());
    const green=T(P.deep,'#7D9651',r()*.7),light=T(P.amber,'#FFF0A6',r()*.65);
    stroke(g,pos,u=>(1-.62*u)*l0*6,green,14);
    stroke(g,u=>{const [x,y]=pos(u);return[x+1.5*l0,y]},v=>(1-v*.76)*l0*2.6,A(light,.8),12);
    for(let k=0;k<(small?2:4);k++){
      let [x,y]=pos((.12+.15*k)+.2*r());
      const dir=(r()>.48?1:-1);
      let ang=-PI/2+dir*(.27+.78*r())+wind*.24;
      const color=T(green,k%2?P.lagoon:'#C39C42',r()*.58);
      leaf(g,x,y,h*(.22+.48*r()),ang,l0*(6+r()*14),color,P,small);
    }
    at(g,top[0],top[1],-.32+m*.82+.04*sin(t*3+seed),l0,l0,()=>{
      const end=136+29*r();
      const path=v=>bez([[0,0],[77,-52],[end-21,36],[end,87]],v);
      const base=path(0);
      stroke(g,path,v=>4.6-3.1*v,P.ochre,14);
      stroke(g,path,v=>2.2-v,light,14);
      const clusters=small?7:13;
      const grains=[];
      for(let a=0;a<clusters;a++){
        const v=(a+r()*.65)/clusters;
        const [x,y]=path(v), d=a%2===0?1:-1;
        let nx=x+(6+r()*24)+d*(12-v*19),ny=y+(8+r()*26)+d*(14*(1-v));
        let c=T(P.ochre,light,r()*.91);
        L(g,x,y,nx,ny,c,1.62);
        for(let k=0;k<(small?2:4);k++){
          let u=(k+1)/(small?2:4),tx=M(x,nx,u),ty=M(y,ny,u);
          let angle=.72+.77*r()+v*.19-.23*wind+(k%2?-.48:0);
          let size=6+r()*6;
          grains.push([tx,ty,size,angle,c]);
        }
      }
      if(!small)f.signature(()=>{
        // A dry ultramarine spine develops a spreading wet edge. Stains follow the ear's tangent.
        const s=glaze;
        for(let j=0;j<6;j++){
          let v=.19*j,[x,y]=path(v),[x1,y1]=path(v+.027);
          let angle=Math.atan2(y1-y,x1-x);
          const amount=(.53+.43*sin(v*25+seed)**2)*s;
          S(g,x+cos(angle)*amount*.4,y+9+sin(angle)*amount*.4,amount*.8,12+j*.65,angle,P.ultra,.67);
          at(g,x,y+9,angle,1,1,()=>{
            B(g,'M0 0 Q'+amount*.45+' -5 '+amount+' 1 Q'+amount*.32+' 6 0 0',A(P.ultra,.87));
            L(g,amount*.2,4,amount*.8,5,A(P.deep,.86),2)
          })
        }
      });
      for(let [x,y,size,a,c] of grains){
        let tx=x+size*.8*cos(a),ty=y+size*.8*sin(a);
        O(g,tx,ty,size,size*.414,c,a,P.deep,small?.4:.86);
        if(small)continue;
        O(g,tx+1.2,ty-1,size*.73,size*.186,light,a);
        L(g,tx,ty,tx+cos(a)*size*2.46,ty+sin(a)*size*2.46,A(light,.85),.72)
      }
      if(!small)f.signature(()=>{
        stroke(g,path,v=>2.1-1.48*v,P.ultra,18);
        for(let k=0;k<7;k++){
          let [x,y]=path(k/7+.02);
          O(g,x,y,1.85,.96,P.white)
        }
      })
    })
  }
  function rice(g,f,z,where) {
    const P=f.P,t=f.t,r=R(1749+where);
    const cam=z.cam;
    if(where===0 && cam<1820)g.drawImage(f.memo('bank',()=>surface(1400,912,g=>field(g,P))),-cam*.77-248,-6);
    // The first wave arrives at successive stems a little later and with less strength.
    if(cam<(where?1400:1700)) {
      const n=where?30:68;
      for(let j=0;j<n;j++){
        const pos=r(),x=(where?795:818)*pos-221-cam*(where?1.25:.84);
        let ground=where?1122+r()*120:800+110*r();
        const scale=where?.76+r()*.69:.43+.3*r();
        let h=(where?356:272)+(1-pos)*(where?280:190)+r()*127;
        h*=1-.25*pos;
        const fseed=where*1542+j;
        if(x<-650)continue;
        // Measure the common gust at the centre; retain an advected delay on the individual leaves.
        let gust=gustAt(t-pos*.82+.38);
        let amount=gust+.09*cos(fseed*1.24+t*3.62);
        const halo=f.shot===0?z.wash:9+97*gustAt(4.8);
        at(g,x,ground,0,1,1,()=>panicle(g,f,fseed,h,scale,amount,halo,!where,j))
      }
    }
    if(!where)return;
    const rng=R(12345);
    let spread=.86-.3*E(4,6,t);
    // A second bank slips past the bottom edge near the end. Its tips briefly cut the reflections.
    for(let j=0;j<112;j++){
      let x=rng()*2530-110-cam*1.58, y=1199;
      let l=98+rng()**1.6*440*(.06+clip((870-x)/1040)*.83)+(x>1570?130:0);
      let angle=-PI*.5+(rng()-.4)*1.81+.22*gustAt(t-x*.0008);
      let width=8+rng()**2*33;
      const tint=T(P.shadow,j%3?P.deep:'#70995C',rng()*.87);
      if(x>-490)leaf(g,x,y,l,angle,width,tint,P,false)
    }
    for(let j=0;j<49;j++){
      let x=1690+4250+rng()*1380-cam*1.36;
      let y=1151+109*rng();
      const l=159+rng()**1.52*458,scale=.56+.57*rng();
      if(x>2410 || x<-510)continue;
      at(g,x,y,.028*sin(j+t),-1,1,()=>panicle(g,f,8766+j,l,scale,.22*sin(j*.81+2.3*t),18,j<38,j))
    }
  }

  // Articulated egret. The far and near wings carry different projections and share a shoulder clock.
  function wing(g,f,z,near) {
    let {phase,spread,dive,glide}=z;
    if(spread<=.006)return;
    const P=f.P,side=near?1:-1;
    const a=cos(phase),finger=cos(phase-.58);
    let sweep=M(a,.29,glide),tip=M(finger,.14,glide);
    let reach=(.88+.1*abs(sweep))*(near?1:.87);
    let breadth=(near?1:-1)*(1-abs(sweep))*.66;
    let wrist=[40-91*breadth+side*-34,-167*sweep*reach-18];
    let elbow=[-26-side*32-16*breadth,-85*sweep-19];
    let shoulder=[25,0];
    const outer=v=> {
      let u=min(1,v/.64);
      const dx=-79-226*u+68*u*u;
      let lx=near?1:-1;
      const shear=-side*(60+177*(1-pow(abs(tip),1.18)));
      let x=M(dx+shear,-168,E(.5,1,v));
      let y=-M((349-78*u*u)*tip*reach+14+29*cos(u*2),14,E(.46,1,v))-15*sin(v*PI);
      // Change projection without shortening the primaries into a zero-width line at horizontal.
      if(!near)x+=58+42*sin(PI*v);
      y+=side*21*(1-abs(tip))*(1-v);
      return [x,y]
    };
    const inner=v=>bez([wrist,elbow,[-102,-28*sweep-8],[-118,3]],v);
    const leading=outer(0);
    const pale=near?P.white:'#C4DBD4',slate=near?'#72A0A7':'#45788B';
    at(g,11,-17,(1-spread)*(near?-.12:.07),.71+.29*spread,spread,()=>{
      const shape=new Path2D();
      shape.moveTo(...shoulder);
      shape.quadraticCurveTo(elbow[0]+72,elbow[1],wrist[0],wrist[1]);
      shape.quadraticCurveTo(wrist[0]+6,M(wrist[1],leading[1],.66),leading[0],leading[1]);
      for(let j=0;j<=26;j++){
        const [x,y]=outer(j/26);shape.lineTo(x+6,y*.93)
      }
      shape.quadraticCurveTo(-28,33,shoulder[0],shoulder[1]);shape.closePath();
      B(g,shape,G(g,-191,leading[1],24,0,pale,near?'#DBE7D5':'#8DB4B8',slate),A(P.ultra,.7),2.3);
      const count=16, rng=R(near?45:37);
      const turn=clip((sweep+1)/2);
      for(let j=count;j>=0;j--){
        const t=(j+.23)/count,p=inner(t),e=outer(t);
        let len=hypot(e[0]-p[0],e[1]-p[1]);
        const angle=Math.atan2(e[1]-p[1],e[0]-p[0]);
        const w=9+10*(1-t)+3*sin(PI*t);
        let tipLen=len+5*rng();
        const bend=-(9+21*(1-t))*sweep;
        at(g,p[0],p[1],angle,1,1,()=>{
          const d=new Path2D();d.moveTo(-8,0);
          d.bezierCurveTo(tipLen*.24,bend*.4-w*1.3,tipLen*.87,bend*.7-w,tipLen,0);
          d.bezierCurveTo(tipLen*.96,5,tipLen*.56,bend+.99*w,-8,w*.55);d.closePath();
          const c=T(slate,pale,.64+.27*rng());
          B(g,d,G(g,1,0,tipLen,0,slate,c,pale),A(P.slate,.65),1.06);
          f.signature(()=>{
            C.clip(g,d,()=>{
              S(g,tipLen*.28,bend*.6+7,tipLen*.76,11,0,P.ultra,.51);
              stroke(g,v=>[tipLen*v,.63*bend*sin(PI*v)+1],v=>2.36*(1-v),A(P.ultra,.78),9);
              for(let k=0;k<11;k++){
                const v=k*.063+.19,h=.63*bend*sin(PI*v);
                L(g,v*tipLen,h,v*tipLen+16,h+w,A(P.white,.76),.95)
              }
            });
            broken(g,d,A(P.ultra,.6),.89,12,11,6*j)
          })
        })
      }
      // Coverts seal the feather roots while rolling over the wrist.
      const first=outer(.05);
      const coverts=[shoulder,[wrist[0]+36,wrist[1]*.66],[wrist[0]+13,wrist[1]*.96],first];
      const ridge=v=>bez(coverts,v);
      const quill=v=>bez([[-105,5],[-154,-85*sweep],[(first[0]-70)*.9,first[1]*.59],first],v);
      let arr=[];
      for(let j=0;j<=25;j++)arr.push(ridge(j/25));
      for(let j=25;j>=0;j--)arr.push(quill(j/25));
      poly(g,arr,G(g,-108,-16,44,-121*sweep,slate,pale,pale));
      for(let m=0;m<2;m++){
        for(let i=0;i<16;i++){
          let u=i/18,p=ridge(u),q=quill(min(u+.17,1));
          let strength=(1-m*.39)*(.87+.16*rng()),dim=(m?.54:.25)+.33*rng();
          let dest=[M(p[0],q[0],strength),M(p[1],q[1],strength)];
          stroke(g,w=>[M(p[0],dest[0],w)-sin(w*PI)*4,M(p[1],dest[1],w)-sin(w*PI)*4*sweep],
                 w=>(1-pow(w,2.5))*((1-u)*19+6),G(g,...p,...dest,pale,T(slate,pale,dim)),9)
        }
      }
      stroke(g,ridge,h=>14*(1-h),pale,18);
      O(g,4,0,32,16,near?'#ECF1DB':'#91B8B6',-.28*sweep);
      f.signature(()=>{
        stroke(g,ridge,h=>2*(1-h),A(P.ultra,.72),21);
        for(let j=0;j<5;j++){
          let p=ridge(j*.145);
          L(g,p[0]-3,p[1]-2,p[0]+2,p[1]+3,A(P.ochre,.93),1.6)
        }
      })
    })
  }
  function legs(g,f,z){
    const P=f.P;
    for(let leg=0;leg<2;leg++){
      const s=leg?1:-1,k=z.fold,t=z.t;
      const root=[-12+s*19,17];
      const lift=E(5.26+.042*leg,5.85+.09*leg,t),pull=E(5.14,5.44,t);
      const compress=z.crouch;
      const len=M(177,201,pull)-54*compress;
      // Foot positions counter the body's forward shift before losing contact.
      const foot=[M(s*26-z.lean-17*pull,-295+27*s,lift),M(len,74+s*10+3*sin(t*2.6),lift)];
      let knee=[M(root[0]-10-52*compress,-142,lift),M(len*.55,53+6*s,lift)];
      const h=leg?'#314F5B':'#244353';
      L(g,...root,...knee,h,9);L(g,...knee,...foot,h,5.6);
      L(g,root[0]+2,root[1],knee[0]+1,knee[1],P.reed,2.2);
      L(g,knee[0]+1,knee[1],foot[0]+1,foot[1],P.ochre,1.18);
      O(g,...knee,5.6,7.5,h,.55);
      at(g,...foot,PI*lift,1,1,()=>{
        for(let y=0;y<3;y++){
          let e=[28+(y%2)*11,(y-1)*5+y];
          stroke(g,v=>[e[0]*v,e[1]*v-4*sin(v*PI)],v=>3.45-2.56*v,h,9);
        }
        O(g,1,0,6,3.3,P.ochre);
      })
    }
  }
  function head(g,f,z) {
    const {neck,t,crouch,flight}=z,P=f.P;
    const hx=143+30*neck-22*flight+15*crouch;
    const hy=-201+54*neck+28*crouch+144*flight;
    const n0=[[18,2],[M(94,102,flight),M(1,28,flight)],[M(117,103,flight),M(-58,0,flight)],[M(66,92,flight),M(-89,-24,flight)]];
    const n1=[n0[3],[M(23,81,flight),M(-116,-48,flight)],[M(57,90,flight),hy-8],[hx-8,hy+2]];
    // Move the inner curve forward in flight, retaining an S beneath the beak.
    const curve=t=>t<.49?bez(n0,t/.49):bez(n1,(t-.49)/.51);
    const width=v=>M(69,32,E(0,.6,v))+12*E(.7,1,v)-flight*(10*bell(v,.48,.23));
    stroke(g,curve,v=>width(v)+5,P.slate,54);
    stroke(g,curve,width,G(g,20,25,hx,hy,'#B0D2C8',P.white,P.white),54);
    const strand=v=>{const [x,y]=curve(v);return [x-9,y+2]};
    f.signature(()=>{
      stroke(g,strand,v=>M(18,4,v),A(P.slate,.22),46);
      for(let k=0;k<10;k++){
        let n=k*.092;
        stroke(g,t=>{let [x,y]=curve(n+t*.061);return[x-14,y+3]},t=>1.76*(1-t),A(P.ultra,.59),8)
      }
    });
    at(g,hx,hy,.014+.1*neck+.044*sin(t*1.62)-.083*flight,1,1,()=>{
      for(let i=0;i<6;i++){
        let l=70+i*9;
        stroke(g,u=>[-21-u*l,-9+10*u+9*u*u+u*(5*cos(5*u+t*4+i*.214)+i*5)],v=>(3.9-v*3.8),i%2?P.white:P.bluewhite,19)
      }
      B(g,'M-36 0 Q-32 -31 -1 -28 Q29 -26 40 -7 L38 13 Q-9 33 -34 13Z',P.white,A(P.slate,.83),1.9);
      B(g,'M17 -6 Q35 -5 51 0 L51 10 L20 13 Q12 4 2 8Z',P.amber);
      B(g,'M31 -6 Q103 0 162 8 Q97 13 33 13 Q45 5 31 -6Z',G(g,30,0,151,6,P.sun,P.ochre,P.shadow),P.deep,1.55);
      B(g,'M33 7 L162 8 L49 12Z',A(P.deep,.86));
      L(g,47,-1,121,5,P.glow,1.3);
      O(g,58,2,5,.94,P.deep,.07);
      const op=1-.96*(bell(t,1.324,.064)+bell(t,4.56,.052)+bell(t,8.07,.046));
      O(g,12,-3,9.4,9.5*op,P.deep);O(g,12,-3,7.7,7.8*op,P.amber);
      O(g,13,-3,5.36,5.49*op,P.shadow);O(g,14.7,-4.98,1.71,1.73*op,'#FFFFFF');
      B(g,'M-18 -6 Q-3 -17 21 -12',null,A(P.slate,.47),1.23);
    })
  }
  function egret(g,f,z) {
    const P=f.P;
    legs(g,f,z);
    wing(g,f,z,false);
    head(g,f,z);
    at(g,0,0,-.066-.1*z.crouch,1,1,()=>{
      for(let j=0;j<8;j++) {
        const p=[[-57,-18],[-109,-5+j*5],[-166,26+j*5],[-203-j*4,40+j*3]];
        stroke(g,v=>bez(p,v),v=>(1-v**2)*24+1,T(P.white,P.slate,j/10),18)
      }
      const body=B(g,'M-178 32 C-134 -22 -112 -69 -8 -52 Q30 -45 64 -57 C122 16 45 76 -57 56 Q-95 45 -178 32Z',
                   G(g,-10,-59,1,69,P.white,P.white,'#B4D4CC','#6491A0'),A(P.slate,.9),1.54);
      B(g,'M-53 7 Q27 60 74 19 Q38 70 -38 56 L-103 39Z',A(P.bluewhite,.64));
      g.save();
      g.globalAlpha*=1-.9*z.spread;
      const folded=B(g,'M39 -33 C-40 -75 -127 -50 -181 14 Q-206 36 -239 49 Q-82 52 3 13 Q30 2 39 -33Z',
                    G(g,-71,-47,-40,49,P.white,'#E7EAD8','#96BEBB',P.slate),null);
      for(let j=0;j<12;j++){
        let x=-27+j*5,y=-42+3*j;
        const p=[[x,y],[x-48,y+4],[-111-j*3,33-4*j],[-190-j*.87,47-2.5*j]];
        stroke(g,v=>bez(p,v),v=>(1-v**2)*13,T(P.bluewhite,P.white,.45+j/25),14)
      }
      f.signature(()=>{
        C.clip(g,folded,()=>{
          S(g,-126,33,103,6,-.27,P.ultra,.64);
          for(let i=0;i<4;i++)L(g,-57-41*i,26-5*i,-107-24*i,30+5*i,A(P.ultra,.83),1.22)
        });
        broken(g,body,A(P.ultra,.68),1.52,27,12,5)
      });
      g.restore();
      for(let i=0;i<8;i++){
        const pt=[[-29,-34+i*6],[-80,-53+i*14],[-161,19+i*4],[-203-i*6,33+i*5+4*sin(z.t*4+i*1.74)]];
        stroke(g,v=>bez(pt,v),v=>3.2*(1-v),P.white,17)
      }
    });
    wing(g,f,z,true);
  }

  function gustAt(t){
    return clip(.074+.14*(1+sin(2.45*t-1))+.77*bell(t,2.31,.534)+.52*bell(t,4.05,.38));
  }
  const spurt=t=>max(0,t-5.16);
  function distance(t) {
    let u=spurt(t);
    return 433*(u-.49+.49*exp(-u/.49))+104*(1-cos(1.56*u))*E(0,.7,u);
  }
  function follow(t){
    return 19*t+distance(t)-364*E(11,16,t);
  }
  function state(f) {
    const t=f.t,cam=follow(t),lean=21*bell(t,3.36,.7)+18*E(4.85,5.2,t);
    const flight=E(4.9,6.38,t);
    const neck=.58*bell(t,3.43,.67)+.085*sin(t*2.4)*(1-flight);
    const crouch=bell(t,5.04,.22);
    const lift=E(5.24,5.69,t);
    const spread=E(4.96,5.685,t);
    const u=max(0,t-5.68);
    const glide=.89*E(8.6,9.7,t)*(1-E(11.24,12.17,t));
    const phase=u*TAU*.825+.83*(1-exp(-u*1.64))-.48*E(9.61,10.1,t);
    const scale=1.018+.088*E(5.1,7.3,t)-.241*E(7.9,10.1,t)-.714*E(10.74,16.44,t);
    const x=1066+lean-cam+distance(t)+219*E(5.46,8,t)-65*E(8,10.12,t)+195*E(11.15,16,t);
    const plane=841+24*E(7.3,9.2,t)-287*E(10.7,16.7,t);
    const rise=E(5.24,6.5,t);
    const stillY=841-scale*(177-54*crouch+24*E(5.14,5.44,t));
    let y=M(stillY,480,rise)+56*E(7.9,9.4,t)-208*E(11.98,16,t);
    // Descent reaches the water only once the wing is extended rather than in its downward beat.
    y+=184*E(8.78,9.87,t)*(1-E(11.08,12.24,t));
    y+=spread*(1-glide)*sin(phase+.97)*21*scale+5*sin(3*t)*flight;
    let toe=x-(lean+14)*scale;
    let kickSpeed=bell(t,5.575,.226);
    const speed=clip((distance(t+.01)-distance(t-.01))/11.91);
    const val=f.bind([gustAt(t),kickSpeed,speed][f.shot]);
    const wash=f.shot===0?val:0;
    const kick=f.shot===1?val:32;
    const skid=f.shot===2?val:60+490*clip((speed-.25)/.75);
    return {t,cam,phase,glide,spread,lean,crouch,scale,x,y,neck,flight,plane,wash,kick,skid,speed}
  }
  function glaze(g,P,where,len,width,power,seed,sep) {
    const r=R(seed);
    g.save();g.globalAlpha*=clip(power);
    for(let i=0;i<9;i++) {
      let x=where[0]+(r()-.45)*134,y=where[1]+(i-4)*sep+r()*2;
      let distance=(.63+.51*r())*len;
      let w=width*(.27+r()*.92);
      let q=i%2===0?1:-1;
      S(g,x-distance*.43,y,distance*.73,w*2.21,-.013*q,P.ultra,.69);
      // Accumulated pigment leaves an irregular broken rim at the tail of the mark.
      stroke(g,t=>[x-t*distance,y+q*1.82*sin(6*t+i)],t=>w*sin(t*PI)**.61,A(P.ultra,.73),18);
      let a=r()*.23,b=a+.13+r()*.14;
      L(g,x-distance*a,y+w*.53,x-distance*b,y+1+w*.53,A(P.glow,.93),max(.9,w*.31));
      O(g,x-distance-.05*len,y-2,distance*.09,w*.27,P.ultra);
    }
    g.restore()
  }
  function ripples(g,f,z){
    const {t,x,y,cam,plane,skid,scale,kick}=z,P=f.P;
    const x0=1066-cam;
    if(t<8){
      // Small expanding rings start at the fixed feet.
      for(let j=0;j<8;j++){
        let q=(t*.38+j/8)%1;
        const w=(28+q*154)*(1+E(5.2,6.6,t));
        O(g,x0+14,844,w,2+q*19,null,0,A(j%2?P.seafoam:P.sun,.76*pow(1-q,1.12)),2.4*(1-q))
      }
    }
    const contact=E(5.25,5.51,t)*(1-E(5.75,7.36,t));
    if(contact>0){
      S(g,x0,841,210,24,0,P.deep,.62*contact);
      f.signature(()=>glaze(g,P,[x0+47,848],kick,5.5,contact,'push',6.3))
    }
    const close=E(8.02,9.71,t)*(1-E(11.5,13.12,t));
    if(close>.001) {
      S(g,x,plane,211*scale,31*scale,0,P.deep,close*.49);
      for(let n=0;n<4;n++)O(g,x-130,plane,scale*(110+48*n),scale*(4+6*n),null,0,A(P.seafoam,close*(1-n*.21)),1.43);
      f.signature(()=>glaze(g,P,[x+27,plane+4],skid*scale,5.8,close,37,7.9*scale))
    }
    const r=R('suspended');
    if(t>5.25&&t<7.63) {
      for(let i=0;i<143;i++){
        const start=5.267+r()*.38,u=t-start,dx=40+352*r(),vy=94+480*r();
        const px=x0+41+r()*33-dx*u,py=838-u*vy+489*u*u;
        const s=.57+r()**2*4;
        if(u<0 || py>852)continue;
        const a=.95*clip((852-py)/18);
        O(g,px,py,s,s*(1+abs(u*1.7-.46)*2.4),A(i%4?P.glow:P.ultra,a),u<.3?-.56:.41);
      }
    }
  }
  function reflection(g,f,z,layer) {
    const {t,x,y,scale:s,plane}=z;
    let edge=plane;
    const refrain=.73;
    const r=R(2181);
    g.save();
    g.beginPath();g.rect(0,edge,1920,1080-edge);g.clip();
    for(let m=0;m<188;m++) {
      const yy=m*3.62,sy=467+(edge-yy/refrain-y)/s;
      if(sy<5||sy>930)continue;
      const h=3.12+r(),dx=sin(yy*.14+t*4.3)*10+sin(yy*.083-t*3)*3;
      g.globalAlpha=(.37+.32*r())*clip(1-yy/530);
      g.drawImage(layer,0,sy-4/s,960,4.9/s,x-480*s+dx,edge+yy,960*s,h)
    }
    g.restore()
  }
  function draw(g,f){
    const z=state(f),P=f.P;
    flow(g,f,z);
    rice(g,f,z,0);
    const bird=f.memo('feather-paper',()=>surface(960,940,()=>{}));
    const bg=bird.getContext('2d');
    bg.clearRect(0,0,960,940);
    at(bg,480,467,0,1,1,()=>egret(bg,f,z));
    reflection(g,f,z,bird);
    ripples(g,f,z);
    g.drawImage(bird,z.x-480*z.scale,z.y-467*z.scale,960*z.scale,940*z.scale);
    rice(g,f,z,1);
    // A few wind-borne chaffs bridge the opening action and lift-off.
    const r=R(876);
    for(let k=0;k<57;k++){
      let x0=r()*1375-350,v=65+151*r(),y0=492+548*r(),a=r()*TAU;
      let u=max(0,z.t-1.01),x=x0+v*u-z.cam*1.2,y=y0+55*cos(a+u*2.39)-66*E(1,3,z.t);
      let rad=r()*4.9,alpha=.91*E(1,2.5,z.t)*(1-E(5.76,7.86,z.t));
      if(x>-25&&x<1950&&alpha>.01)O(g,x,y,1+rad,rad*.4,A(k%3?P.sun:P.white,alpha),a+u*3.23)
    }
    g.save();g.globalCompositeOperation='overlay';g.globalAlpha=.197;
    g.drawImage(f.memo('paper',paintpaper),0,0);g.restore();
  }
  return draw
})();
function draw(g,f){Fen(g,f)}
