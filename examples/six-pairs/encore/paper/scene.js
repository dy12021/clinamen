// Rain Gauge • The private greenhouse crossing. Three original drawings share this camera.
// World X follows the grade, +Z points to the near edge of the viaduct. Local y points down.
const greenLine=(()=>{
 const variant=0, paper=variant===0, grid=variant===1, foam=variant===6
 const {clamp:sat,rand:random,tint,alpha,paint,gradient,clip,poly,line,oval,local,surface,stain}=C
 const {sin,cos,max,min,sqrt,atan2,hypot,exp,abs,pow,PI,floor}=Math,tau=PI*2
 const mix=(a,b,t)=>a+(b-a)*t, ss=(a,b,x)=>{let t=sat((x-a)/(b-a));return t*t*(3-2*t)}
 const grade=x=>.095*x+33*sin(x/368+.25)+4.8*sin(x/139-.6)
 const ground=x=>[x,grade(x),0]
 const lens=u=>{
    const t=u*299/30
    const tr=-1770+3450*u+190*u*u
    const wanted=-1200+2450*u+203*sin(u*tau)-46*sin(2*tau*u)
    const yaw=.538-.144*ss(.18,.67,u)+.074*ss(.69,.89,u)+.021*cos(u*tau)
    const el=.242+.053*sin(t*.63-.5)
    let cx=tr-wanted, cy=grade(cx), dir=cos(yaw), az=sin(yaw), sq=sin(el), co=cos(el),F=2795
    let zoom=.95+.164*sin(PI*u),dy=923-26*sin(t*.57)
    function p(x,y,z=0){
       const d=x-cx, v=y-cy, dp=d*az+z*dir, k=zoom*F/max(840,F-dp*co+v*sq)
       return [722+(d*dir-z*az)*k,dy+(v*co+dp*sq)*k,k]
    }
    const axle=238,front=grade(tr+axle),rear=grade(tr-axle)
    const h=(rear+front)/2,slope=(front-rear)/(2*axle)
    // Project the unsprung wheel contact and a small spring displacement separately.
    const trackBend=grade(tr)-h
    const spring=sat(.46+trackBend*.034+.12*sin(.0115*tr+.76)+.094*sin(.016*tr+1.6)+.035*cos(t*7))
    const shell=1-.041*spring,flat=sat((1-shell)/.041)
    const pressure=sat((slope-.004)/.176)
    // Midpoint quadrature along the wet rail. Angle comes from distance, not a timer.
    let travel=0,dx=(tr+1770)/192
    for(let j=0;j<192;j++){
       const xx=-1770+(j+.5)*dx
       travel+=dx*hypot(1,.095+33/368*cos(xx/368+.25)+4.8/139*cos(xx/139-.6))
    }
    const angle=travel/44.1
    const up=(1-cos(angle))*.5
    const car=(x,y,z=0)=>p(tr+x,h+x*slope-43+(y+43)*shell+trackBend*.06,z)
    const road=(x,z=0,off=0)=>p(x,grade(x)+off,z)
    return {u,t,tr,cx,cy,p,car,road,yaw,el,pressure,flat,up,angle,h,slope,spring,zoom}
 }
 function shape(pts){
    const p=new Path2D();p.moveTo(pts[0][0],pts[0][1])
    for(let j=1;j<pts.length;j++)p.lineTo(pts[j][0],pts[j][1])
    p.closePath();return p
 }
 function tab(g,a,b,col,w){line(g,a[0],a[1],b[0],b[1],col,w)}
 function seg(g,pts,c,w){
    if(w<=0)return
    g.beginPath();g.moveTo(...pts[0].slice(0,2))
    for(let i=1;i<pts.length;i++)g.lineTo(...pts[i].slice(0,2))
    g.strokeStyle=c;g.lineWidth=w;g.stroke()
 }
 function between(a,b,t){return [mix(a[0],b[0],t),mix(a[1],b[1],t)]}
 function seq(n,fn){return Array.from({length:n},(_,j)=>fn(j,j/(n-1)))}
 function ovalAt(g,p,w,h,c,m=null,edge=1){oval(g,p[0],p[1],w,h,c,0,m,edge)}
 function rail(g,cam,x1,x2,z,y,c,w,N=62){
    const side=seq(N,(j,q)=>cam.road(mix(x1,x2,q),z,y))
    seg(g,side,c,w)
 }
 function disc(g,x,y,r,col,op=1){
    if(r<.001)return
    const p=g.createRadialGradient(x,y,0,x,y,r)
    p.addColorStop(0,alpha(col,op));p.addColorStop(.26,alpha(col,.48*op));p.addColorStop(.58,alpha(col,.12*op));p.addColorStop(1,alpha(col,0))
    g.fillStyle=p;g.fillRect(x-r,y-r,r*2,r*2)
 }
 function spark(g,x,y,r,col){
    if(r<=.25)return
    poly(g,[[x-r,y],[x-r*.18,y-r*.14],[x,y-r*1.25],[x+r*.15,y-r*.11],[x+r,y],[x+r*.12,y+r*.1],[x,y+r],[x-r*.17,y+r*.13]],col)
 }
 function arc(g,x,y,r,q,a,b,c,w,rot=0){
    g.beginPath();g.ellipse(x,y,r,q,rot,a,b);g.strokeStyle=c;g.lineWidth=w;g.stroke()
 }
 function easeTint(a,b,x){return tint(a,b,sat(x))}
 function light(g,p,r,c,par=1){
    disc(g,p[0],p[1],r*4,c,.43*par)
    ovalAt(g,p,r,r,alpha(c,par))
    if(r>3)ovalAt(g,p,r*.53,r*.53,alpha('#fffefa',par))
 }
 function qgrad(g,a,b,stops){
    let d=g.createLinearGradient(a[0],a[1],b[0],b[1])
    for(const [t,c] of stops)d.addColorStop(t,c);return d
 }
 function facet(g,V,A,B,U,D,ink,w=1){
    const p=shape(V),M=between(V[0],V[2],.5)
    paint(g,p,A,ink,w)
    poly(g,[V[0],V[1],M],B)
    poly(g,[V[3],V[0],M],U)
    poly(g,[V[2],V[3],M],D)
    return p
 }

 // Surface studies. Flat folded paper, drawn luminous diagonals, and concave transparent shells.
 function grain(f){
    return f.memo('pulp',()=>surface(756,756,(g)=>{
       let r=random(4071),data=g.createImageData(756,756)
       for(let j=0;j<data.data.length;j+=4){
         const tone=r()>.5?255:0
         data.data[j]=data.data[j+1]=data.data[j+2]=tone
         data.data[j+3]=Math.floor((.07+.93*r())*(paper?19:grid?10:12))
       }
       g.putImageData(data,0,0)
       if(paper)for(let k=0;k<3400;k++){
          let x=r()*756,y=r()*756,l=r()*9,a=r()*tau
          line(g,x,y,x+cos(a)*l,y+sin(a)*l,r()>.5?'#54484019':'#ffffff25',r()*.58+.2)
       }
    }))
 }
 function inkX(g,A,B,D,E,col,sw,bloom=0){
    const m=between(A,D,.5),n=between(B,E,.5),ctr=between(m,n,.5)
    for(let [a,b] of [[A,D],[B,E],[between(A,B,.5),between(E,D,.5)],[between(A,E,.5),between(B,D,.5)]])
       tab(g,a,b,col,sw)
    if(bloom)light(g,ctr,bloom,'#ffef73')
    return ctr
 }
 function bubble(g,x,y,rx,ry,P,variation=0,dim=0,conc=0){
    // The ascending left highlight, bent lip and edge colour are local to each shell.
    if(rx<.2||ry<.2)return
    local(g,x,y,0,rx,ry,()=>{
       const sky=tint(P.edge,P.pearl,.34+variation*.46)
       const deep=tint(P.leaf,P.ink,.37+.39*dim+.14*variation)
       const skin=g.createRadialGradient(-.12,-.19,.02,0,.02,1.01)
       skin.addColorStop(0,tint(P.pearl,deep,.11+dim*.41))
       skin.addColorStop(.46,tint(P.petal,P.mid,.2+.56*dim))
       skin.addColorStop(.73,tint(P.petal,P.low,.57+.24*dim))
       skin.addColorStop(.898,deep)
       skin.addColorStop(.958,tint(deep,P.edge,.68))
       skin.addColorStop(1,tint(P.ink,P.pearl,.25))
       oval(g,0,0,1,1,skin,0,alpha(P.ink,.76),.036)
       arc(g,0,.01,.921,.9,-2.8,-1.18,alpha(P.edge,.9),.102)
       arc(g,0,.01,.88,.87,-2.06,-1.37,alpha(P.pearl,.98),.053)
       arc(g,.02,.05,.85,.82,.23,1.66,alpha(P.petal,.81),.082)
       arc(g,0,.02,.99,.985,-.56,.42,alpha(P.edge,.87),.056)
       if(conc>.001){
          let w=.10+.65*conc
          const dent=gradient(g,.16,-w,-.13,w,P.ink,P.leaf,P.petal,P.pearl)
          oval(g,0,.02,w,w*.91,dent,-.33,P.ink,.025)
          arc(g,0,.02,w*.995,w*.918,.16,2.24,P.edge,.051,-.33)
       }
       oval(g,-.41,-.51,.20,.079,alpha(P.pearl,.89),-.53)
       if(rx>12)oval(g,-.14,-.66,.05,.046,P.pearl)
    })
 }
 function rim(g,V,P,c,lightness=1){
    if(paper){
        poly(g,V,c,P.cut,1.28*lightness)
        tab(g,V[0],V[1],P.pearl,1.5*lightness)
    }else{
        poly(g,V,c,grid?alpha(P.edge,.89):alpha(P.ink,.58),1.73*lightness)
        tab(g,V[0],V[1],grid?P.lamp:P.edge,1.9*lightness)
    }
 }
 function veil(g,c,op){g.save();g.globalAlpha*=op;g.fillStyle=c;g.fillRect(-990,-100,3420,1800);g.restore()}
 function drops(g,x,y,s,P,hot){
    if(s<.65)return
    oval(g,x,y,s,s*1.05,alpha(P.ink,.33),0,alpha(P.edge,.66),s*.17)
    oval(g,x-.32*s,y-.32*s,.39*s,.22*s,P.pearl,-.64)
    arc(g,x,y,s*.87,s*.87,.25,1.5,grid?P.lamp:P.pearl,max(.7,s*.17))
    if(hot) spark(g,x-s*.55,y-s*.47,hot,P.lamp)
 }
 function metal(g,a,b,P){
    return gradient(g,...a,...b, P.steel,P.edge,P.pearl,P.steel,P.ink)
 }
 function finishPrint(g,f,cam){
    const P=f.P
    const vign=g.createRadialGradient(708,670,550,690,680,1150)
    vign.addColorStop(0,alpha(P.cut,0))
    vign.addColorStop(.68,alpha(P.cut,paper?.05:.11))
    vign.addColorStop(1,alpha(P.cut,paper?.17:.35))
    g.fillStyle=vign;g.fillRect(0,0,1440,1440)
    g.drawImage(grain(f),0,0,1440,1440)
 }

 // Hydrangeas are modelled as separate florets, sorted on a dome. Only the static rosettes are cached.
 function leaf(g,x,y,a,size,P,r,tier){
    local(g,x,y,a,size,size,()=>{
       const L=tint(P.ink,P.leaf,r()*.67+.07)
       const pts=[[-2,0]]
       for(let sign of [-1,1]){
          for(let j=1;j<33;j++){
             let u=sign===-1?j/32:1-j/32
             let k=sin(u*PI),d=j%2===0?1:.85
             pts.push([186*u,sign*61*k**.84*d-37*u*u])
          }
       }
       let p=poly(g,pts,L,alpha(P.cut,paper?.93:.55),1.6)
       clip(g,p,()=>{
          poly(g,[[0,0],[175,-35],[198,-89],[119,-139],[11,-121]],grid?P.low:tint(L,P.edge,.33))
          for(let k=0;k<8;k++){
             const u=.114*k,b=175*u,h=-34*u*u
             let high=sin(PI*(u+.09))
             seg(g,[[b+53,h+high*65],[b,h],[b+47,h-high*88]],alpha(P.edge,grid?.85:.42),1.9)
          }
       })
       tab(g,[0,0],[186,-37],alpha(P.pearl,grid?.85:.67),2.1)
       if(tier&&r()>.33)drops(g,64+r()*38,-27,r()*10+3,P)
    })
 }
 function sepal(g,P,x,y,l,w,k,c,q){
    local(g,x,y,k,1,1,()=>{
       const pts=[[0,-1],[l*.4,-w*.77],[l*.88,-w*.72],[l,w*.01],[l*.76,w*.79],[l*.32,w*.66]]
       if(paper){
          const low=tint(P.mid,c,.41+.2*q)
          poly(g,pts,c,alpha(P.ink,.74),1.1)
          poly(g,[pts[0],pts[1],pts[2],pts[3]],tint(P.pearl,c,.42))
          poly(g,[pts[0],pts[3],pts[4]],low)
          tab(g,pts[0],pts[3],alpha(P.pearl,.87),1.25)
          tab(g,pts[4],pts[5],alpha(P.ink,.76),1)
       }else if(grid){
          const v=shape(pts)
          g.fillStyle=gradient(g,0,0,l,0,P.low,c);g.fill(v)
          g.strokeStyle=alpha(P.edge,.9);g.lineWidth=1.48;g.stroke(v)
          tab(g,pts[1],pts[4],alpha(P.pearl,.43),1)
          tab(g,pts[0],pts[3],P.edge,1.1)
          tab(g,pts[2],pts[3],P.lamp,1.6)
       }else{
          bubble(g,.55*l,0,.61*l,w*.77,P,q,.2+q*.5)
       }
    })
 }
 function hydrangea(f,index){
    return f.memo('floret'+index,()=>surface(600,600,g=>{
       const P=f.P,r=random(index+'petal314')
       for(let j=0;j<9;j++){
         let a=(j+.3)*tau/9+r()*.45
         leaf(g,298+cos(a)*97,308+sin(a)*94,a,r()*.47+.67,P,r,true)
       }
       const tone=r(),cols=paper?[P.pearl,P.cloud,P.edge]:grid?[P.edge,P.pearl,P.low]:[P.petal,P.edge,P.pearl]
       const base=tint(cols[0],cols[1+(index%2)],tone)
       const y0=279
       oval(g,299,y0+12,178,167,gradient(g,246,73,305,397,P.petal,P.ink))
       const arr=[]
       for(let j=0;j<92;j++){
          let angle=j*2.399963+r()*.18
          const rho=sqrt((j+.35)/92),depth=sqrt(1-rho*rho)
          const x=cos(angle)*rho,y=sin(angle)*rho
          arr.push([300+x*170+r()*6,y0+164*y,depth,x,y])
       }
       for(let [x,y,z,i,j] of arr.sort((a,b)=>a[2]-b[2])){
          const a=r()*tau,l=18+z*10+r()*7
          const amount=sat(.38+.36*z-.24*j-.16*i+r()*.2)
          let bg=grid?tint(P.mid,base,.28+.5*amount):tint(P.low,base,amount)
          if(paper)bg=tint(P.low,P.cloud,amount)
          const q=r()
          oval(g,x+4,y+6,l*.99,l*.88,alpha(P.cut,.38))
          local(g,x,y,atan2(j,i),.54+.48*z,1,()=>{
            for(let p=0;p<4;p++){
               let angle=a+p*PI/2+.11*r()
               let t=tint(bg,P.pearl,r()*.21)
               sepal(g,P,cos(angle)*1.5,sin(angle)*1.5,l*(.84+.19*r()),l*(.68+.16*r()),angle,t,q)
            }
            oval(g,0,0,l*.169,l*.169,P.ink)
            oval(g,-.65,-.73,l*.121,l*.119,P.lamp)
            if(q>.89)drops(g,l*.14,l*.41,l*.18,P)
          })
       }
    }))
 }
 function hedges(g,f,cam,near){
    let P=f.P,t=f.t
    // Nearer flower crowns move past the camera faster than their neighbours at the far rail.
    for(let row=0;row<2;row++){
       const dist=near?(row?650:420):(row?-284:-553)
       const gap=near?(row?274:206):176
       for(let j=-20;j<=21;j++){
          const r=random('hedge'+j+'/'+row+near)
          let x=j*gap+r()*42,z=dist+53*r(),height=near?(row?214:109):(-86-r()*109)
          let pt=cam.road(x,z,height+(r()-.5)*103)
          const [X,Y,K]=pt
          let radius=(near?96+65*r()+row*22:83+53*r())*K
          if(X< -radius*1.75||X>1440+radius*1.75||Y>1440+radius*1.6||Y< -radius)continue
          const q=(cam.tr-x)/341,amp=exp(-.39*q*q)
          const a=(.006+.061*amp)*sin(2*t+j*.75)+.014*sin(1.45*t+2*j+row)
          let w=2.93*radius
          const k=(Math.abs(j)+row*3+(j<0?2:5))%9
          local(g,X,Y+radius*.96,a,1,1,()=>{
             g.drawImage(hydrangea(f,k),-w/2,-radius*.96-w*.445,w,w)
             let key=sin(t*1.82+4*j+row)
             if(key>.81&&near)spark(g,radius*.25,-radius*1.63,(key-.81)*67,P.lamp)
             if(near){
                const flight=(t*.31+.456*j+row*.19+29)%1
                const f0=ss(.38,1,flight)
                if(flight<.86)drops(g,-radius*.49-20*f0,radius*(-1.49+.9*flight+7.7*f0*f0),2.6+4.2*K,P)
             }
          })
       }
    }
 }
 // At the far end of the bridge the slipstream lifts loose sepals, not the whole hedge.
 function wake(g,f,c){
    const P=f.P
    for(let j=0;j<40;j++){
       const r=random(6987+j)
       const a=(c.t-5.87-r()*2.64)/(1.6+1.9*r())
       if(a<=0||a>=1)continue
       const x0=285+701*r()
       const sign=j%2?1:-1
       const x=x0+sign*sin(a*6+8*r())*86+(395*r()+40)*a
       const z=457-576*a+35*sin(4*a+2*r())
       const h=67+68*r()+a*50-(224+228*r())*sin(a*PI*.9)
       const pt=c.road(x,z,h),spin=31*r()+10*a
       const mag=ss(0,.16,a)*ss(1,.7,a)*(.44+r()*.73)*pt[2]
       if(mag<=.02)continue
       local(g,pt[0],pt[1],spin,mag,mag*(.14+.86*abs(cos(spin*1.2))),()=>{
          sepal(g,P,-11,0,22,13,.06,grid?P.edge:P.pearl,r())
          if(grid&&j%4===0)light(g,[0,1],2.3,P.lamp)
       })
    }
 }
 function seeds(g,f,cam,fg){
    let P=f.P,r=random(fg?75:711)
    for(let j=0;j<(fg?34:112);j++){
       const X=r()*1860,Y=r()*1740,W=.72+r()**2*2.2
       const a=r()*tau+.91*f.t
       let x=((X+2630-cam.cx*(fg?.98:.32)+sin(a*1.8)*48+28*f.t)%1860)-205
       let y=(Y+f.t*(24+6*W)+sin(a*2.36)*22)%1740-160
       if(x< -50||x>1490||y< -24||y>1500)continue
       if(!fg||j%3){
         let br=max(0,sin(a*1.93))**6
         oval(g,x,y,W,W,alpha(P.pearl,.18+.7*br))
         if(br>.45)spark(g,x,y,br*W*3,grid?P.lamp:P.pearl)
       }else{
         let l=W*3.3
         local(g,x,y,2*a,1,.6+.4*cos(4*a),()=>{
           poly(g,[[-l,0],[0,-l*.53],[l,-2],[l*.4,l*.5]],P.petal,P.low,.52)
           poly(g,[[-l,0],[0,-l*.53],[l,-2]],grid?P.lamp:P.pearl)
         })
       }
    }
 }

 // The conservatory. Two storeys of cast arches, trapezoidal glass panes and a round lantern.
 function manor(g,P,x,y,size,seeds){
    local(g,x,y,0,size,size,()=>{
      const r=random(seeds),tone=tint(P.cloud,P.hill,.46+.40*r())
      const base=tint(P.city,P.hill,r()*.76),dark=tint(P.low,P.city,.2+.33*r())
      poly(g,[[0,26],[70,-25],[120,17],[120,280],[0,280]],tone,dark,1)
      poly(g,[[120,17],[164,8],[164,280],[120,280]],base,dark,2)
      poly(g,[[-8,30],[70,-30],[109,-38],[166,9],[119,22],[70,-19]],dark)
      for(let i=0;i<4;i++)for(let j=0;j<6;j++){
         const px=12+i*27,py=54+j*34
         g.fillStyle=r()>.78?P.pearl:base;g.fillRect(px,py,13,22)
         line(g,px,py+13,px+13,py+13,tone,1.4)
         if(grid)line(g,px,py+22,px+9,py+22,P.lamp,1)
      }
      line(g,0,35,119,28,P.edge,3)
      line(g,14,-2,14,-46,dark,7);line(g,8,-46,20,-46,dark,4)
      oval(g,65,14,12,12,base)
      oval(g,65,14,8,8,P.edge)
    })
 }
 function dome(g,P,x,y,s,depth=1){
    local(g,x,y,0,s,s,()=>{
       const R=258,H=250,rv=14
       const dark=paper?P.ink:P.cut
       const light=grid?P.edge:P.pearl
       const body=gradient(g,-R,-H,R,0,P.mid,P.cloud,P.hill,P.city,P.low)
       g.fillStyle=body;g.fillRect(-R,0,2*R,414)
       for(let j=0;j<2;j++)for(let k=-5;k<=5;k++){
          const a=k*tau/24,cx=R*sin(a)*.975,w=24*cos(a)+4
          const yy=j*183+91
          const v=new Path2D();v.moveTo(cx-w,yy+95);v.lineTo(cx-w,yy-12)
          v.bezierCurveTo(cx-w,yy-77,cx+w,yy-77,cx+w,yy-12);v.lineTo(cx+w,yy+95);v.closePath()
          paint(g,v,gradient(g,cx,yy-42,cx,yy+76,P.low,P.mid,P.ink),dark,3)
          paint(g,v,null,alpha(light,.5),1.2)
          line(g,cx,yy+99,cx,yy-53,light,1.5)
          line(g,cx-w,yy-18,cx+w,yy-18,P.edge,2.2)
          for(let m=-1;m<3;m++)line(g,cx-w,yy+12+23*m,cx+w,yy+12+23*m,alpha(P.edge,.8),1.45)
          if(grid)inkX(g,[cx-w,yy],[cx+w,yy],[cx+w,yy+41],[cx-w,yy+41],P.edge,1.5,2.5)
          if(foam)bubble(g,cx,yy-22,w*.66,w*.80,P,.28,.46)
       }
       for(let j=0;j<3;j++){
          const yy=183*j
          line(g,-R-12,yy,R+12,yy,dark,19)
          line(g,-R-14,yy-6,R+14,yy-6,light,5)
          line(g,-R-12,yy+3,R+12,yy+3,P.edge,2)
       }
       const domePoint=(a,u)=>{
         let q=u*PI/2
         return [sin(a)*R*cos(q), -H*sin(q)+rv*cos(a)*cos(q)]
       }
       const shell=new Path2D()
       shell.ellipse(0,0,R,H,0,PI,tau);shell.closePath()
       paint(g,shell,body,dark,3)
       const panes=13
       for(let j=0;j<panes;j++){
          const a=PI*(j/panes-.5),b=PI*((j+1)/panes-.5),mid=(a+b)*.5
          for(let m=0;m<6;m++){
             const u=m/6,v=(m+1)/6
             let A=domePoint(a,u),B=domePoint(b,u),D=domePoint(b,v),E=domePoint(a,v)
             let k=.44+.35*cos(1.75*mid+.93)+.09*cos(j*.98+m*1.8)
             if(paper){
                const base=tint(P.low,P.cloud,k)
                poly(g,[A,B,D],base,P.mid,1)
                poly(g,[A,E,D],tint(base,P.pearl,.45),P.mid,1)
             }else{
                poly(g,[A,B,D,E],alpha(tint(P.mid,P.edge,k),.63),P.low,1.3)
                if(grid&&m<5)inkX(g,A,B,D,E,alpha(P.edge,.61),1,((j+m)%3===0?1.6:0))
                if(foam&&m<5){
                    const q=between(A,D,.5),w=(B[0]-A[0])*.414
                    bubble(g,q[0],q[1],max(1,w),(A[1]-E[1])*.38,P,k,m*.1)
                }
             }
          }
          seg(g,seq(32,(i,v)=>domePoint(a,v)),dark,5.4)
          seg(g,seq(32,(i,v)=>domePoint(a+.01,v)),light,1.88)
       }
       for(let j=0;j<=6;j++){
          const u=j/6,pt=seq(48,(_,v)=>domePoint((v-.5)*PI,u))
          seg(g,pt,dark,j===0?12:4.1)
          seg(g,pt.map(([x,y])=>[x,y-2]),light,2.55)
       }
       // Lantern and a flower finial.
       g.fillStyle=dark;g.fillRect(-45,-318,90,77)
       for(let k=-2;k<=2;k++){
         g.fillStyle=tint(P.hill,light,.67);g.fillRect(k*17-5,-309,11,53)
       }
       poly(g,[[-59,-313],[-39,-337],[0,-358],[39,-337],[59,-313]],P.mid,dark,4)
       for(let x=-32;x<48;x+=16)line(g,0,-362,x,-313,light,1.6)
       line(g,0,-359,0,-402,dark,3.2)
       oval(g,0,-365,7,7,P.lamp,0,dark,2)
       line(g,-55,-249,55,-249,dark,9);line(g,-55,-251,55,-251,light,3)
       if(grid)lightDot(g,0,-397,P)
    })
 }
 function lightDot(g,x,y,P){light(g,[x,y],4,P.lamp);spark(g,x,y,14,P.lamp)}
 function backdrop(f){
    return f.memo('city',()=>surface(2700,1210,g=>{
       const P=f.P,r=random('rain stop 625')
       // Bank of cloud cutouts.
       for(let l=0;l<3;l++){
          for(let i=0;i<13;i++){
            let cx=i*249+r()*147,cy=123+r()*351+79*l
            let base=tint(P.hill,P.cloud,.73-.09*l)
            if(foam){
               for(let k=-3;k<=3;k++){
                  let rx=(1-abs(k)/5)*80*r()+18
                  g.globalAlpha=.47
                  bubble(g,cx+k*48,cy-18*cos(k),rx,rx,P,r(),.09)
                  g.globalAlpha=1
               }
            }else{
               g.save();g.globalAlpha=grid?.17:.62
               const cloud=shape([[cx-194,cy+9],[cx-107,cy-8],[cx-38,cy-51],[cx+17,cy-41],[cx+43,cy-17],[cx+139,cy-12],[cx+206,cy+4],[cx+22,cy+17]])
               paint(g,cloud,base,paper?P.pearl:P.edge,2)
               tab(g,[cx-178,cy+7],[cx+26,cy+6],paper?P.hill:P.edge,1.25)
               g.restore()
            }
          }
       }
       for(let j=0;j<4;j++){
          let phase=1.89*j
          let points=seq(132,(k,u)=>[2700*u,538+j*81+61*sin(27*u+phase)+41*cos(36*u-3*phase)+r()*39])
          let sky=tint(P.hill,P.mid,.18*j)
          poly(g,[...points,[2700,1210],[0,1210]],sky)
          if(!foam)seg(g,points,grid?P.edge:P.pearl,1.7)
          if(paper)for(let i=0;i<131;i+=2){
              let p=points[i],b=points[i+1]
              poly(g,[p,b,[p[0]-65,p[1]+170]],alpha(P.cloud,.33))
          }
       }
       for(let i=-3;i<40;i++)manor(g,P,i*84,710+r()*131,.48+.35*r(),i+973)
       for(let j=0;j<2;j++){
          let size=j===0?.49:.76
          for(let i=-2;i<8;i++)dome(g,P,150+i*448+71*j,633+r()*103-60*j,size)
       }
       for(let i=-2;i<10;i++){
          let x=i*305
          let p=new Path2D()
          p.moveTo(x,890);p.lineTo(x,610);p.bezierCurveTo(x,427,x+305,427,x+305,610);p.lineTo(x+305,890)
          paint(g,p,null,P.low,21)
          paint(g,p,null,P.edge,7)
          tab(g,[x-13,464],[x+305,464],P.low,13)
          tab(g,[x-13,456],[x+305,456],P.edge,5)
       }
       dome(g,P,390,590,1.08);dome(g,P,2204,550,1.06)
       dome(g,P,1406,531,1.13)
       // Petal-shaped fanlight in the main facade.
       local(g,1406,649,0,1,1,()=>{
          oval(g,0,0,107,107,P.cut,0,P.edge,6)
          for(let n=0;n<16;n++){
             local(g,0,0,n*PI/8,1,1,()=>{
                oval(g,0,-57,9,39,P.hill,0,grid?P.lamp:P.edge,2)
                line(g,0,-9,0,-106,P.mid,1.8)
             })
          }
          oval(g,0,0,23,23,P.edge,0,P.low,4)
       })
       if(grid)for(let j=0;j<610;j++){
          let x=2700*r(),y=493+277*r()
          light(g,[x,y],r()*1.8,P.lamp,.83)
       }
       const h=gradient(g,0,0,0,1050,alpha(P.air,0),alpha(P.air,paper?.18:.13),alpha(P.hill,.25))
       g.fillStyle=h;g.fillRect(0,0,2700,1100)
    }))
 }
 function city(g,f,cam){
    const P=f.P
    g.fillStyle=gradient(g,0,0,0,1100,grid?P.ink:P.air,grid?P.mid:P.cloud,P.hill,P.ink)
    g.fillRect(0,0,1440,1440)
    let sx=268-cam.cx*.039,sy=256+27*sin(PI*cam.u)
    disc(g,sx,sy,396,grid?P.edge:P.pearl,.46)
    oval(g,sx,sy,112,112,grid?P.edge:P.pearl,0,alpha(P.lamp,.5),4)
    if(foam)bubble(g,sx,sy,108,108,P,.18,0)
    if(grid)for(let k=0;k<8;k++)oval(g,sx,sy,132+k*17,132+k*17,null,0,alpha(P.edge,.22),1.6)
    let shift=-657-cam.cx*.293
    g.drawImage(backdrop(f),shift,-cam.cy*.48-53+cam.el*268)
    disc(g,1040-cam.cx*.17,268,668,grid?P.edge:P.cloud,grid?.08:.3)
    if(!grid)disc(g,sx,sy,280,P.pearl,.52)
    // Distant flitting birds.
    for(let j=0;j<6;j++){
       let x=898+j*38-48*cam.t, y=162-74*abs(sin(j*.39))+13*sin(j*4+cam.t)
       let k=7+(j%3)*2.7, f0=sin(8*cam.t+j*4)*k
       seg(g,[[x-k,y+f0],[x-3,y-2],[x,y+1],[x+6,y-3],[x+k,y+f0-3]],grid?P.lamp:P.ink,1.64)
    }
 }

 function runningWay(g,f,cam){
   const P=f.P,road=cam.road,x0=cam.cx-2350,x1=cam.cx+1620
   function lane(z,Z,h,H,c){
      const a=seq(61,(_,q)=>road(mix(x0,x1,q),z,h))
      const b=seq(61,(_,q)=>road(mix(x1,x0,q),Z,H))
      poly(g,[...a,...b],c)
   }
   lane(255,275,0,840,P.low)
   for(let j=-18;j<20;j++){
      const x=j*250,pt=road(x,267,30)
      if(pt[0]< -490||pt[0]>1760)continue
      const R=(u,v)=>road(x+u,267,v)
      const arch=seq(31,(_,q)=>R(119-108*cos(q*PI),171-108*sin(q*PI)))
      poly(g,[...arch,R(228,515),R(9,515)],P.cut,P.ink,8)
      seg(g,arch,P.edge,4)
      if(grid)inkX(g,R(2,19),R(228,19),R(228,52),R(2,52),P.edge,1.5,2.7)
      else if(foam)for(let k=0;k<4;k++){let [cx,cy,r]=R(30+k*62,34);bubble(g,cx,cy,12*r,15*r,P,.47,.69)}
      else for(let d of [32,39,50])tab(g,R(0,d),R(249,d),d===50?P.ink:P.mid,3.75)
   }
   lane(-295,264,0,0,gradient(g,0,440,0,1120,grid?P.low:P.mid,P.steel,grid?P.low:P.edge))
   for(let j=-31;j<=28;j++){
      const x=j*79
      const pts=[road(x,-261,0),road(x+71,-261,0),road(x+71,237,0),road(x,237,0)]
      if(pts[1][0]<-339||pts[0][0]>2030)continue
      poly(g,pts,alpha(j%2===0?P.cloud:P.ink,.078),alpha(P.edge,.2),1)
      tab(g,road(x,-240),road(x,216),alpha(P.pearl,.43),1)
      if(grid)tab(g,pts[1],pts[3],alpha(P.edge,.36),1.2)
   }
   for(let j of [-252,-85,85,243,256]){
       rail(g,cam,x0,x1,j,0,P.cut,j==-85||j==85?10:7)
       rail(g,cam,x0,x1,j,-3,grid?P.lamp:P.pearl,j===85?4:2.2)
   }
   if(paper)rail(g,cam,x0,x1,263,10,P.cloud,16)
   let r=random(82)
   for(let k=0;k<580;k++){
      let x=(r()-.5)*4960,z=r()*485-242
      const p=road(x,z),q=road(x+16+r()*15,z,.3)
      const glow=.11+.28*r(),sz=.53+r()*1.4
      if(p[0]<-50||p[0]>1460)continue
      tab(g,p,q,alpha(P.pearl,glow),sz)
   }
   // Broken reflection in water under moving vehicle. All points lie on the same grade.
   for(let j=0;j<72;j++){
       let x=cam.tr+428-r()*832,z=49+r()*179
       let z1=road(x,z),z2=road(x+2+r()*25,z)
       tab(g,z1,z2,alpha(j%6===0?P.lamp:P.low,.32+.36*r()),r()*6+2)
   }
   for(let j=0;j<33;j++){
       let z=114+j*4,x=cam.tr+380+sin(j*5+.26*cam.t)*13
       tab(g,road(x-16-r()*15,z),road(x+15+r()*11,z),alpha(P.lamp,(1-j/40)*.82),2.4)
   }
   for(let j=0;j<5;j++){
      let x=-406+j*287,phase=(cam.t*.65+j*.53)%1,p=road(x,144+j%2*32)
      if(phase>.78)continue
      oval(g,p[0],p[1],3+phase*44,2+phase*9,null,cam.slope+.13,alpha(P.pearl,.74*(1-phase)),1.62)
   }
   // Rails behind the car, splayed iron stanchions and wet catenary.
   for(let j=-5;j<=5;j++){
      let x=j*899+165,b=road(x,-281),c=road(x,-281,-610)
      if(b[0]<-1000||b[0]>1850)continue
      tab(g,b,c,P.ink,13*b[2]);tab(g,road(x+5,-281),road(x+5,-281,-610),P.edge,2)
      tab(g,road(x,-281,-590),road(x,54,-590),P.ink,8)
      tab(g,road(x,-281,-493),road(x,16,-590),P.ink,4.4)
      tab(g,road(x,-281,-576),road(x,55,-576),P.edge,2.2)
      for(let k of [-260,-150,-4]){
        let p=road(x,k,-590);ovalAt(g,p,7*b[2],13*b[2],P.mid,P.ink,2)
      }
      if(grid)light(g,c,4,P.lamp)
      tab(g,road(x,0,-620),road(x,0,-562),P.ink,3)
      for(let [z,h,sl] of [[0,-562,0],[-10,-620,41],[-281,-581,16]]){
        const cable=seq(30,(_,v)=>road(x+899*v,z,h+sl*4*v*(1-v)))
        seg(g,cable,P.ink,z?1.61:3.5)
        if(z===-10)for(let u of [.25,.5,.75])tab(g,road(x+899*u,z,h+sl*4*u*(1-u)),road(x+899*u,0,-562),P.low,1.4)
        if(z===0){
           for(let j=0;j<11;j++){
              let u=(j+.35)/11,p=road(x+899*u,0,-558)
              drops(g,p[0],p[1],2.1,P,j%3===1?3:0)
           }
        }
      }
   }
 }
 function rollingStock(g,f,cam){
    const P=f.P,n=cam.car,R=cam.road,x0=cam.tr
    const screen=(x,y)=>n(x,y,122)
    const snout=(x,y)=>n(377,y,122-x)
    const top=(x,z)=>n(x,-360,z)
    const w=n(0,-125,0)[2],sun=grid?P.lamp:P.pearl
    function quad(F,x,y,X,Y){
       return [F(x,y),F(X,y),F(X,Y),F(x,Y)]
    }
    function bar(F,x,y,X,Y,c,stroke=null,width=1){
       return poly(g,quad(F,x,y,X,Y),c,stroke,width)
    }
    function hline(F,x,y,X,Y,col,width){tab(g,F(x,y),F(X,Y),col,width)}
    function circleAt(F,x,y,rx,ry,c,edge,width=1){
       const p=seq(39,(_,q)=>F(x+cos(tau*q)*rx,y+sin(tau*q)*ry))
       return poly(g,p,c,edge,width)
    }
    // Underframe. Four rolling wheels use independent local coordinates at the rail surface.
    const groundShadow=seq(26,(_,q)=>R(x0-398+q*812,-128,0))
    poly(g,[...groundShadow,...seq(26,(_,q)=>R(x0+402-q*814,167,0))],alpha(P.cut,.53))
    for(let z of [-85,85]){
       const F=(x,y)=>n(x,y,z)
       bar(F,-346,-91,341,-46,P.cut)
       for(let wheel of [-286,-184,184,286]){
         let hub=(x,y)=>cam.p(x0+wheel+x,grade(x0+wheel)-44.1+y,z)
         for(let [r,color] of [[44.3,P.cut],[39.3,P.edge],[34.5,P.ink],[28.5,P.steel]])circleAt(hub,0,0,r,r,color,null)
         for(let j=0;j<9;j++){
           let a=cam.angle+tau*j/9
           hline(hub,cos(a)*6,sin(a)*6,cos(a)*31,sin(a)*31,P.edge,2.8)
         }
         circleAt(hub,0,0,13,13,grid?P.lamp:P.low,P.ink,2)
         circleAt(hub,0,0,5,5,P.pearl,null)
       }
       for(let i of [-1,1]){
          bar(F,139*i,-65,316*i,-40,P.ink,P.low,2)
          for(let j=0;j<4;j++)hline(F,200*i,-46-j*5,260*i,-46-j*5,P.edge,1.3)
       }
    }
    bar(screen,-375,-336,377,-78,P.mid,P.cut,4*w)
    bar(snout,0,-336,244,-78,P.low,P.cut,3*w)
    // Reflected sky and riders live inside their own apertures.
    function sash(F,left,right,i,isFront){
       const y=-303,Y=-182,m=(left+right)/2,a=F(m,y),b=F(m,Y)
       bar(F,left-4,y-6,right+4,Y+7,P.steel,P.ink,1.3*w)
       let glass=bar(F,left,y,right,Y,qgrad(g,a,b,[[0,P.cut],[.42,P.low],[1,grid?P.hill:P.edge]]),P.edge,1.6*w)
       clip(g,glass,()=>{
          let x=m+(right-left)*.077*sin(2*i)+sin(cam.t*2+i)*1.9
          hline(F,left+6,-277,right-5,-277,alpha(P.pearl,.29),2*w)
          if(i%3!==0||isFront&&i===12){
             let gy=-238-9*cos(5*i)+(isFront?0:4*sin(1.7*cam.t+i))
             let profile=tint(P.cut,P.low,i%2?.18:.52)
             circleAt(F,x,gy,11.75,15,profile,null)
             poly(g,[F(x+9,gy-6),F(x+14,gy+3),F(x+9,gy+4)],profile)
             circleAt(F,x-1,gy+43,21.5,33,profile,null)
             bar(F,x-5,gy+6,x+5,gy+27,profile)
             if(isFront){
                bar(F,x-14,gy-15,x+14,gy-10,profile)
                bar(F,x-13,gy-11,x+18,gy-8,profile)
             }else if(i%2===0)circleAt(F,x-11,gy-6,7,7,profile,null)
             else{
                let elbow=[x+9,gy+32],hand=[x+14,gy+19+sin(i+cam.t)*3]
                hline(F,x-3,gy+25,...elbow,profile,7*w)
                hline(F,...elbow,...hand,profile,6*w)
                circleAt(F,...hand,3.8,4,profile,null)
             }
          }
          // A moving reflection traverses multiple panes, respecting the mullions.
          for(let m=-2;m<7;m++){
             let xx=-479+221*m+cam.u*379-(isFront?44:0)
             poly(g,[F(xx,y-18),F(xx+35,y-18),F(xx-19,Y+18),F(xx-60,Y+18)],alpha(P.pearl,.185))
             hline(F,xx-9,y-18,xx-72,Y+18,alpha(P.edge,.42),1.8*w)
          }
          hline(F,left,y+5,left,Y,P.ink,6*w)
          hline(F,left,y+24,right,y+24,grid?P.edge:P.low,3.4*w)
          if(grid)hline(F,left,y+26,right,y+26,P.lamp,1.1*w)
          for(let j=0;j<4;j++){
            let shift=(.19*j+.297*i+cam.t*.12)%1
            let p=F(left+5+((i*12+j*13+532)%(max(4,right-left-10))),mix(y,Y,shift))
            drops(g,p[0],p[1],1.45*w,P)
          }
       })
       hline(F,left-1,Y+3,right+1,Y+3,sun,2.6*w)
    }
    for(let [F,l,r,isFront] of [[screen,-375,376,false],[snout,0,244,true]]){
       bar(F,l,-336,r,-165,grid?P.low:paper?P.cloud:P.air,P.ink,2*w)
       bar(F,l,-327,r,-316,grid?P.hill:P.pearl,P.cut,1.6*w)
       bar(F,l,-175,r,-78,isFront?P.mid:P.low,P.ink,2*w)
       for(let [y,Y,col] of [[-175,-162,P.ink],[-169,-160,sun],[-156,-151,P.edge],[-94,-87,sun],[-85,-77,P.ink]]){
          bar(F,l,y,r,Y,col)
       }
       if(isFront){
          sash(F,14,74,12,true);sash(F,87,155,14,true);sash(F,169,230,18,true)
          for(let [x,a] of [[47,.65],[122,.18],[199,.51]]){
             const ang=sin(4.5*cam.t)*Math.exp(-cam.t*1.24)*.67+a
             let qx=x-sin(ang)*76,qy=-176-cos(ang)*76
             hline(F,x,-178,qx,qy,P.cut,3*w)
             hline(F,qx-15,qy+5,qx+23,qy-3,P.ink,4*w)
          }
       }else{
          for(let j=0;j<7;j++)sash(F,-228+66*j,-173+66*j,j+3,false)
          for(let k of [-1,1]){
             let left=k===1?247:-363
             bar(F,left,-317,left+115,-78,P.steel,P.ink,2*w)
             for(let j=0;j<2;j++){
                let x=left+7+j*54
                bar(F,x,-312,x+48,-83,paper?P.cloud:P.mid,P.ink,w*1.7)
                sash(F,x+7,x+41,15,false)
                bar(F,x+6,-160,x+42,-99,P.low,P.ink,1.5*w)
                hline(F,x+6,-160,x+42,-160,P.edge,2*w)
                hline(F,x+37,-161,x+37,-133,sun,2.4*w)
             }
             bar(F,left-9,-86,left+120,-69,P.cut,P.ink,1.5);hline(F,left-9,-80,left+120,-80,P.edge,w*3)
             for(let d of [-5,116])hline(F,left+d,-239,left+d,-109,sun,2.9*w)
          }
       }
    }
    const mark=quad(screen,-226,-149,226,-97),mask=shape(mark)
    paint(g,mask,paper?P.hill:P.mid,P.cut,1.85)
    f.target(mask)
    f.signature(()=>clip(g,mask,()=>{
      const value=cam.measure
      if(paper){
         for(let j=0;j<10;j++){
            let left=-226+45.2*j,right=left+45.2,delta=36-value
            let upper=screen(left,-149),low=screen(left,-97),flank=screen(left+delta,-97),crease=screen(right,-149)
            poly(g,[upper,low,flank],P.cut)
            poly(g,[upper,flank,crease],P.pearl)
            poly(g,[crease,flank,screen(right,-97)],P.city)
            tab(g,upper,flank,P.ink,w*1.3)
         }
      }else if(grid){
         for(let j=0;j<18;j++){
            const x=-226+25.13*j,d=4*sin(j*.58+cam.angle)
            let A=screen(x+d,-149),B=screen(x+25.1+d,-149),M=screen(x+25.1-d,-97),D=screen(x-d,-97)
            let k=ss(j-.05,j+.84,value)
            poly(g,[A,B,M,D],tint(P.ink,P.hill,k*.62),P.cut,w)
            const o=inkX(g,A,B,M,D,tint(P.mid,P.edge,.34+.66*k),w*(1+k*.85))
            if(k>.01){
               tab(g,A,M,alpha(P.lamp,k),w*1.83);tab(g,B,D,alpha(P.lamp,k),w*1.55)
               light(g,o,(3.6+3.1*k)*w,P.lamp,k);spark(g,o[0],o[1],8*w*k,P.lamp)
            }
         }
      }else{
         for(let j=0;j<9;j++){
            const pt=screen(-201+50.3*j,-123),k=pt[2]
            const x=pt[0],y=pt[1]
            local(g,x,y,.172,1,1,()=>bubble(g,0,0,25.45*k,25.4*k,P,.22+j*.065,.19,value/27))
         }
      }
    }))
    // Front brasswork: two small marker lights, sunburst hub and deep curved fender.
    for(let u of [34,207]){
       circleAt(snout,u,-132,19,18,P.cut,P.edge,2*w)
       circleAt(snout,u,-132,12,12,P.lamp,P.ink,1.6*w)
       const pt=snout(u,-132);disc(g,pt[0],pt[1],58*w,P.lamp,.49)
       if(foam)bubble(g,pt[0],pt[1],7*w,11*w,P,.6)
    }
    circleAt(snout,121,-128,26,26,P.steel,sun,2.6*w)
    for(let j=0;j<9;j++){
       const a=j*tau/9
       hline(snout,121,-128,121+20*cos(a),-128+20*sin(a),sun,2.5*w)
    }
    circleAt(snout,121,-128,8,9,P.pearl,P.low,w)
    for(let y of [-108,-102,-96]){
       for(let x of [57,148])hline(snout,x,y,x+33,y,P.cut,w*2)
    }
    bar(snout,-6,-88,248,-56,P.cut,P.steel,2*w)
    hline(snout,-5,-81,250,-81,P.edge,4*w)
    for(let x=21;x<235;x+=21)hline(snout,x,-67,x,-39,P.low,3.8*w)
    hline(snout,17,-40,231,-40,sun,3.74*w)
    // Roof cap, conduits and louvres.
    const roof=quad(top,-387,-139,387,139)
    paint(g,shape(roof),gradient(g,...top(-87,-120).slice(0,2),...top(120,136).slice(0,2),P.hill,P.cloud,P.edge),P.ink,4*w)
    for(let a=0;a<2;a++){
       const F=a?((u,y)=>n(387,y,139-u)):((x,y)=>n(x,y,139)), l=a?0:-387,r=a?278:387
       bar(F,l,-360,r,-332,P.low,P.cut,2.1*w)
       hline(F,l,-354,r,-354,grid?P.lamp:P.pearl,2.75*w)
       hline(F,l,-340,r,-340,P.edge,2.6*w)
    }
    for(let x=-352;x<368;x+=43){
       hline(top,x,118,x,-118,alpha(P.low,.5),1.7*w)
       hline(top,x+4,111,x+4,-110,P.pearl,1.35*w)
    }
    for(let x of [-271,-179,179,271]){
       const rim=(a,z)=>n(x+a,-376,z)
       poly(g,[top(x-32,64),top(x+32,64),rim(32,64),rim(-32,64)],P.low,P.ink,w)
       bar(rim,-32,-64,32,64,P.mid,P.ink,1.9*w)
       for(let k=0;k<6;k++)hline(rim,-25,-48+k*17,25,-48+k*17,sun,w*2)
    }
    // The trolley's top shoe follows the wire above its actual track position.
    const pivot=n(-12,-389,0),pant=R(x0-12,0,-562),joint=between(pivot,pant,.52)
    for(let z of [-4,3]){
      let p=[pivot[0]+z,pivot[1]+.35*z],a=[joint[0]-96*w+z,joint[1]-16*w+z*.4]
      let b=[joint[0]+96*w+z,joint[1]+16*w+z*.4],T=[pant[0]+z,pant[1]+z*.2]
      seg(g,[p,a,T,b,p],P.cut,5*w)
      seg(g,[p,a,T,b,p],grid?P.lamp:P.edge,1.28*w)
      for(let v of [p,a,b,T])ovalAt(g,v,4*w,4*w,P.mid,P.ink,w)
    }
    tab(g,R(x0-16,-52,-562),R(x0-13,52,-562),P.ink,7*w)
    tab(g,n(-91,-383,0),n(80,-383,0),P.ink,8*w)
    for(let x of [-70,53])tab(g,n(x,-361,0),n(x,-387,0),P.low,11*w)
    let flick=max(0,sin(cam.t*6.8))**13
    if(grid)light(g,pant,1.84+flick*4,P.lamp)
 }

 function drawTram(g,f){
    const cam=lens(f.u), P=f.P
    cam.measure=f.bind(paper?cam.pressure:grid?cam.up:cam.flat)
    city(g,f,cam)
    seeds(g,f,cam,false)
    hedges(g,f,cam,false)
    runningWay(g,f,cam)
    rollingStock(g,f,cam)
    wake(g,f,cam)
    hedges(g,f,cam,true)
    seeds(g,f,cam,true)
    finishPrint(g,f,cam)
 }
 return drawTram
})()
function draw(g,f){ greenLine(g,f) }
