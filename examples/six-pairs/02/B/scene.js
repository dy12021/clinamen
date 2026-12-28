// 海晴  |  30 fps, 1200 × 1200
// Distances in the slope system. A frame has no dependency on earlier frames.
// Only paint plates, paper samples and the botanical studies are cached.
function draw(g, f) {
  const {PI,cos,sin,sqrt,tan,atan2,abs,pow,floor,max,min,hypot,exp}=Math;
  const {TAU,clamp,mix,ease,rand,tint,alpha:ink,paint,poly,line,oval,gradient:grad,local,clip,surface,stain,ribbon}=C;
  const P=f.P,t=f.t,wait=(start,end)=>ease(start,end,t),light=wait(.15,3.7);
  const pitch=.137,co=1/sqrt(1+pitch*pitch),si=pitch*co;
  const N=788, R=31, Z=1350, X=-810+1570*wait(2.4,8.35),
    E=378+163*wait(0,10),F=1700-155*wait(3.4,6)+75*wait(7.8,9.98),
    H=350-73*wait(.5,4.3)-43*wait(6.7,9.8),base=790-18*wait(1,5)-8*wait(6,9.8),
    D=hypot(E-X,Z),S=(E-X)/D,B=Z/D,theta=atan2(S,B),alt=(base-H)*D/F;
  // Left-handed artist coordinates. y is local height above the incline, z faces the lens.
  function scale(x,z){return F/(D-(x-X)*S-z*B)}
  function p(x,y=0,z=0){
    const s=scale(x,z); return [600+s*((x-X)*B-z*S),H+s*(alt+(x-X)*pitch-y)]
  }
  function crossX(u,z=0){return X+((u-600)*(D-z*B)+F*z*S)/(F*B+(u-600)*S)}
  function progress(time){return -2730+680*time-17.5*time*time}
  const front=progress(t), angle=(front-progress(0))/co/R, turn=angle/TAU;
  const totalTurns=floor((progress(299/30)-progress(0))/co/R/TAU);
  const wet=f.bind(floor(turn)/totalTurns);
  function car(s,h=0,z=0){return p(front+s*co+h*si,h/co,z)}
  const bounce=sin(angle*.39)*.65+sin(angle*.78)*.22;
  function shell(s,h,z){return car(s,h+bounce,z)}
  function quad(g,a,b,c,d,color){return poly(g,[a,b,c,d],color)}
  function lerp(a,b,q){return [mix(a[0],b[0],q),mix(a[1],b[1],q)]}
  function path(g,v,col,w){return poly(g,v,null,col,w,false)}
  function stroke(g,a,b,col,w){line(g,a[0],a[1],b[0],b[1],col,w)}
  function pick(arr,r){return arr[floor(r()*arr.length)]}
  function rect(g,x,y,w,h,c,rad=0,e=null,sw=1){
    if(!e&&!rad){g.fillStyle=c;g.fillRect(x,y,w,h);return}
    let a=new Path2D();a.roundRect(x,y,w,h,rad);return paint(g,a,c,e,sw)
  }
  function blade(g,x,y,dx,dy,size,c,shear=.15){
    let L=hypot(dx,dy)||1, u=-dy*size/L,v=dx*size/L;
    let m=new Path2D();m.moveTo(x,y);
    m.bezierCurveTo(x+u*.8+dx*.12,y+v*.8+dy*.12,x+u*shear+dx*.67,y+v*shear+dy*.67,x+dx,y+dy);
    m.lineTo(x+dx*.7-u*.12,y+dy*.7-v*.12);
    m.quadraticCurveTo(x+dx*.3-u*.66,y+dy*.3-v*.66,x,y);
    paint(g,m,c)
  }
  function star(g,x,y,r,col,opacity=1,angle=0){
    if(r<.1||opacity<.02)return;
    local(g,x,y,angle,r,r,()=>{
      g.globalAlpha*=clamp(opacity);
      stain(g,0,0,1.8,1.6,0,col,.26);
      paint(g,'M0 -1.2Q.08 -.06 .82 0Q.07 .06 0 1.2Q-.075 .06 -.82 0Q-.075 -.07 0 -1.2',col);
    })
  }
  // A small dry bevel and mottled reverse imprint, always in object space.
  function brayer(g,w,h,seed,n,col='#f7efcb',dark='#163245',aspect=1){
    let r=rand(seed);
    for(let i=0;i<n;i++){
      let x=w*r(),y=h*r(),l=(.4+r()**4*6.4)*aspect,dx=(r()-.5)*l;
      blade(g,x,y,l,dx,.5+1.45*r(),ink(r()<.53?col:dark,.05+r()*.23))
    }
  }
  // Draw a paint plate on projected meridians. The plate may contain alpha.
  function plate(g,img,map,n=24,m=3){
    const uv=[],xy=[],faces=[];
    for(let j=0;j<=m;j++)for(let i=0;i<=n;i++){
      let k=xy.length;
      xy.push(map(i/n,j/m));uv.push([i/n*img.width,j/m*img.height]);
      if(i&&j)faces.push([k-n-2,k-n-1,k],[k-n-2,k,k-1])
    }
    C.mesh(g,img,uv,xy,faces,{bleed:.76})
  }
  // Seeded field for the worn edges of ink and the torn silhouettes of clouds.
  function field(key){
    let r=rand(key),a=Float32Array.from({length:65536},()=>r()-.5);
    return function(x,y){
      let u=floor(x),v=floor(y),l=u&255,h=(u+1)&255,m=(v&255)<<8,n=((v+1)&255)<<8;
      x-=u;y-=v;x=x*x*(3-2*x);y=y*y*(3-2*y);
      return mix(mix(a[m+l],a[m+h],x),mix(a[n+l],a[n+h],x),y)
    }
  }
  function cloudPlate() {
    const W=3410,mark=512,m=field('June sky'),warm='#fff7cb';
    return surface(W,1080,(a)=>{
      let pixels=a.createImageData(W,mark+1),data=pixels.data;
      const cloud=[[152,188,207],[213,219,208],[255,239,196],[255,253,224],[255,255,244]];
      for(let y=0;y<=mark;y++)for(let x=0;x<W;x++){
        let i=(W*y+x)*4,Y=(y-130)/415,dx=x-1796,dy=y-310,d2=dx*dx+dy*dy;
        let glow=exp(-d2/106000), gold=exp(-d2/459000),v=clamp((y+20)/560),
          wx=m(x*.007,y*.013),g1=m(x*.015+y*.006,y*.032),
          g2=m(x*.045-y*.017,y*.073),g3=m(x*.19,y*.26);
        let bank=m(x*.0026+y*.00048,y*.0048)+wx*.45+g1*.215+g2*.085+g3*.048+
          .049*sin(x*.009-y*.025)+.11*cos(y*.034)+.03*Y+.11*exp(-((y-440)**2)/1750)-.3*glow;
        let spec=clamp((y-55)/477)**1.5,wh=clamp(glow*.98+gold*.27);
        let rr=mix(62+160*spec,255,wh),gg=mix(157+86*spec,244,wh),bb=mix(183+40*spec,193,wh);
        let fill=clamp((bank-.035)*24+.5);
        if(fill>0){
          let edge=clamp(.98-(bank-.04)*6.7),d=clamp((1.5*edge+Y*.55+gold*1.4+wx*.7+g2*.18+g3*.18+1.2*glow)/3.2);
          let k=floor(d*3.99),a=cloud[k],mixx=.5*((d*3.99)%1),b=cloud[min(k+1,4)];
          rr=mix(rr,mix(a[0],b[0],mixx),fill);
          gg=mix(gg,mix(a[1],b[1],mixx),fill);
          bb=mix(bb,mix(a[2],b[2],mixx),fill);
        }
        let streak=4*wx+4*g2+7*g3;
        data[i]=rr+streak;data[i+1]=gg+streak;data[i+2]=bb+streak;data[i+3]=255
      }
      a.putImageData(pixels,0,0);
      let r=rand(24237);
      stain(a,1796,310,194,177,0,'#ffeeac',.67);
      oval(a,1796,310,55,55,'#fffff8');
      stain(a,1796,310,111,111,0,'#fffdda',.74);
      for(let i=0;i<460;i++){
        let x=r()*W,y=326+r()*180-15*sin(x*.03),l=10+(r()**3)*170;
        blade(a,x,y,l,r()*3-1,1+r()**2*12,ink(warm,.2+r()*.63))
      }
      // A seam of islands in three different dilutions.
      const m1=field(82142);
      for(let q=0;q<3;q++){
        let c=['#90b1c2','#608fa5','#3e7684'][q],
          ix=[[410,1020,1470,2280,2830],[730,1220,2530,3060],[340,940,3050]][q];
        let edge=[];
        for(let i=0;i<=W;i+=2){
          let y=0; for(let s of ix)y+=(65+47*cos(12*s)) * exp(-1*((i-s)/(q===0?271:209))**2);
          y= y*(1.22+.48*m1(i*.012,q)+.19*m1(i*.067,q)) + 6*m1(i*.21,q);
          edge.push([i,522+13*q-y-6*m1(i*.043,q)])
        }
        let k=poly(a,[...edge,[W,570],[0,570]],grad(a,0,360,0,515,c,tint(c,'#fbe7cd',.42)));
        clip(a,k,()=>{
          for(let i=0;i<700;i++){
            let x=r()*W,y=372+147*r();
            blade(a,x,y,-15-r()**2*51,3+r()*20,r()*17,ink(r()<.49?'#fcdfad':c,.1+r()*.22))
          }
        })
      }
      rect(a,0,512,W,574,grad(a,0,512,0,935,'#d6eee1','#82d3ca','#3eaeaf','#3e8c98','#23697c'));
      rect(a,0,512,W,2,'#fff9d4');
      for(let i=0;i<9500;i++){
        let x=W*r(),y=514+560*r()**1.6,z=(y-515)/500,L=3+(10+z*82)*r()**1.73,
          br=exp(-((x-1796)**2)/(13000+z*178000)),
          col=r()<.5+br*.45?'#fffdd2':r()<.45?'#2c718c':'#9bebce';
        blade(a,x,y,L,r()-.35,.5+(1+z*4.6)*r(),ink(col,.11+br*.42+r()*.37))
      }
      stain(a,1796,550,310,328,0,'#ffeea3',.37);
      // Breakwaters. The unpainted slivers between houses become reflected light.
      for(let [xc,yc,len,side] of [[540,581,820,1],[3340,611,1035,-1],[3420,579,1410,-1]]){
        let edge=[];
        for(let i=0;i<len;i+=4){
          let z=i/len,h=6+(1-z)**1.7*(175+36*sin(i*.05)+m1(i*.03,yc)*94);
          edge.push([xc+i*side,yc-h])
        }
        poly(a,[...edge,[xc+len*side,yc],[xc,yc]],grad(a,0,yc-147,0,yc,'#598f8c','#68978b','#487682'));
        for(let i=0;i<len/2;i++){
          let z=r(),x=xc+side*len*z,y=yc-7-(1-z)*r()*(134+23*cos(x*.05)),sz=.32+r()*.8,
            w=sz*(4+r()*22),h=sz*(4+r()*12);
          rect(a,x,y,w,h,pick(['#fff4cf','#d8d1b6','#91b6ac','#97a9ae'],r));
          rect(a,x,y,w,1+sz,pick(['#476e80','#a17c71','#cc7e5b'],r));
          rect(a,x,y+1,w*.26,h,'#608b93')
        }
        for(let i=0;i<78;i++){
          let x=xc+len*r()*side;
          blade(a,x,yc+r()*17,6*side+r()*72*side,0,r()*2.8,ink(i%2?'#e8ffdf':'#32788a',.72))
        }
      }
      brayer(a,W,1080,'salt',30000,'#fff7dd','#245661',2.1)
    })
  }
  function sky(){
    const panorama=f.memo('coast',cloudPlate);
    const distant=(u,v)=>{let ang=(u-2200)/1650+theta;return [600+F*tan(ang),H+(v-512)*F/1650/cos(ang)]};
    const a0=2200-theta*1650;
    // Finite moving crop: do not project the far edge of a 120-degree panorama through the lens.
    const vertices=[],uv=[],faces=[];
    for(let i=0;i<=32;i++){
      let u=clamp(a0+(i-16)*48,0,3410),k=i*2;
      for(let v of [0,1080]){uv.push([u,v]);vertices.push(distant(u,v))}
      if(i)faces.push([k-2,k-1,k],[k,k-1,k+1])
    }
    C.mesh(g,panorama,uv,vertices,faces,{bleed:1.1});
    let [lx,ly]=distant(1796,310);stain(g,lx,ly,354,270,0,'#ffefba',.26*light);
    if(light>.2)oval(g,lx,ly,46*F/1650,46*F/1650,ink('#fffffb',.83*light));
    let r=rand('sea-glints');
    for(let i=0;i<670;i++){
      let u=1170+1560*r(),v=514+200*r()**1.6,phase=r()*TAU,x=distant(u,v);
      if(x[0]<-35||x[0]>1220)continue;
      let w=max(0,cos(phase+t*(1.7+2*r())))**4*(.18+.82*exp(-1*((u-1800)/306)**2));
      blade(g,x[0]+sin(phase+t*1.46)*6,x[1],w*55,0,.5+w*3.7,ink('#ffffd9',w));
      if(i%5===1)star(g,x[0],x[1],11*w,'#fffde0',w)
    }
    for(let [u,v,z,s] of [[1574,585,.73,1],[2029,606,1.08,-1],[2071,572,.55,-1],[2198,544,.34,1]]){
      let [x,y]=distant(u+t*2.7*s,v);if(x<-60||x>1270)continue;
      local(g,x,y+1.4*sin(t*1.8+u),sin(t*2+u)*.04,z*s,z,()=>{
        paint(g,'M-25 -7L20 -6L15 -1L-17 0Z','#427087');
        paint(g,'M-4 -9L-4 -63L-21 -10Z','#fff7d6');
        paint(g,'M-1 -9L-1 -51L14 -9Z','#fff5d6');
        line(g,-3,-65,-3,-7,'#557789',1.2);
        blade(g,-36,2,64,.7,2.5,'#f8fdd7')
      })
    }
    for(let [u,v,z] of [[1535,204,.74],[1594,244,.53],[1541,254,.42],[1338,250,.35],[2110,303,.59],[2165,335,.44]]){
      let [x,y]=distant(u+49*t,v-10*sin(t*1.9+u));
      if(x<-90||x>1300)continue;
      let beat=sin(7.2*t+u)*max(0,cos(1.6*t+u*.1));
      local(g,x,y,sin(t+u)*.23,z,z,()=>{
        let b=15*beat;
        let a=new Path2D();a.moveTo(-31,-8+b);a.quadraticCurveTo(-9,-16+b*.28,0,-3);
        a.quadraticCurveTo(8,-17+b*.42,28,-5+b);a.quadraticCurveTo(9,-9+b*.37,2,2);
        a.quadraticCurveTo(-4,3,-11,-5+b*.2);a.closePath();paint(g,a,'#48657b');
        blade(g,-8,-1,17,1,4,'#fff3cc')
      })
    }
  }


  // Hydrangeas: separately printed leaves, angular four-sepal florets, cool core,
  // warm lip. The florets are foreshortened as the dome turns away.
  function dew(g,x,y,r){
    local(g,x,y,-.35,r,r,()=>{
      oval(g,-.1,.32,1.15,.92,'#102f514b');
      oval(g,0,0,.98,1,grad(g,0,-1,0,1,'#18485499','#5badd485','#e5ffcdaa'),0,'#b8fff38f',.11);
      paint(g,'M-.69 -.24Q-.62 -.84 .2 -.73Q-.01 -.5 -.69 -.24Z','#fffddd');
      oval(g,.46,.48,.15,.13,'#faffe1')
    })
  }
  function leafStudy(key){
    const r=rand(93103+key),lit=key%4,m=['#27685e','#328269','#56a173','#82ad64'][lit],
      dark=['#153f48','#145550','#1b6655','#338965'][lit],lite=tint(m,'#fff598',.33);
    return surface(234,176,(a)=>{
      a.translate(8,88);
      let skew=20*r()-10,Y=u=>sin(PI*u)*skew,U=u=>71*max(0,sin(PI*(u**.87)))**.87;
      for(let k of [1,-1]){
        let points=[[0,0]];
        for(let i=0;i<17;i++){
          let u=i/17,v=(i+.72)/17;
          points.push([212*u,Y(u)+k*U(u)],[212*v-2,Y(v)+k*(U(v)+3+4*r())])
        }
        points.push([213,0]);
        let mask=poly(a,points,k===1?dark:m);
        clip(a,mask,()=>{
          for(let j=0;j<7;j++){
            let u=.085+j*.121,q=u+.17+(.04*r()-.02),x=u*212,y=Y(u),x2=q*212,y2=Y(q)+k*(U(q)+3);
            let edge=new Path2D();edge.moveTo(x,y);
            edge.quadraticCurveTo(x+.3*(x2-x),y+.72*(y2-y),x2,y2);
            edge.lineTo(x+13,y);edge.closePath();
            paint(a,edge,ink(k===1?'#173740':'#b5da71',.16+r()*.18));
            blade(a,x,y,x2-x,y2-y,2+r()*3,ink(lite,.42));
            blade(a,x+8,y,x2-x+2,y2-y,4,ink(dark,.4))
          }
          for(let i=0;i<54;i++) {
            let x=r()*210,y=Y(x/210)+k*r()*67;
            blade(a,x,y,3+r()*13,k*(1+r()*8),r()*7,ink(r()<.6?lite:dark,.12+r()*.3))
          }
          let l=new Path2D();l.moveTo(0,0);l.quadraticCurveTo(86,k*104,213,0);
          paint(a,l,null,ink(lite,.4),3.3)
        })
      }
      ribbon(a,u=>[212*u,Y(u)],u=>3.1*(1-u)+.3,ink(lite,.96));
      for(let i=0;i<1+key%3;i++)dew(a,43+r()*96,18-r()*37,2+r()*6)
    })
  }
  function blossomStudy(key){
    const r=rand('mophead'+key);
    let [shadow,mid,high]=[
      ['#44398a','#6d71d9','#c9d4ff'],['#344789','#508fe4','#a1ecfb'],
      ['#4a398a','#9a79da','#f1c8fa'],['#473686','#8961ca','#ffb9e4'],
      ['#31568f','#529fd3','#cef9f2'],['#5b417e','#c686b9','#ffd8dc'],
      ['#415694','#7782df','#e3e5ff'],['#23548a','#4b8adc','#9edfeb'],
      ['#393974','#6457bd','#dbb6f8'],['#36728a','#91c9c1','#fffcd2']
    ][key%10];
    const z=288,kx=r()*12;
    return surface(z,z,(a)=>{
      a.translate(z*.5,z*.5);a.scale(1,.92+r()*.08);
      let n=35+floor(r()*10),flowers=[];
      for(let i=0;i<n;i++){
        let u=(i+.1)/n,b=i*2.399963+key+.093*r(),h=clamp(u**.545+.032*sin(7*b)-.047*r()),
          x=cos(b)*h,y=sin(b)*h,w=sqrt(1-h*h),size=(23+6.5*r())*(.84+.19*w),
          value=clamp(.19-y*.37+x*.16+w*.28+(r()-.5)*.43);
        let col=value>.52?tint(mid,high,(value-.52)*2):tint(shadow,mid,value*1.92);
        flowers.push({x:x*(106+kx)+4*r(),y:105*y+3*r(),z:w,sz:size,ang:b,rot:r()*TAU,col,value});
      }
      // Mass under the florets, later broken at the margins.
      oval(a,0,7,91+kx,88,tint(shadow,mid,.09));
      for(let {x,y,sz,col} of flowers){
        for(let i=0;i<13;i++){
          let u=r()*TAU,k=r()*sz*.95;
          blade(a,x+cos(u)*k,y+sin(u)*k,5*cos(u+1),-8,6+r()*11,tint(shadow,col,.11+.62*r()))
        }
      }
      for(let {x,y,z,sz,ang,rot,col,value} of flowers.sort((l,m)=>l.z-m.z)){
        local(a,x,y,ang,sz*(.55+.47*z),sz,()=>{
          a.rotate(rot);
          for(let j=0;j<4;j++){
            let size=.81+r()*.32,lit=sin(ang+rot+PI*j/2)*.164+.12*r();
            let color=tint(col,lit>0?high:shadow,abs(lit)*1.55),
              pale=tint(color,'#fffac9',.22+.19*value);
            local(a,0,0,j*PI/2+.18*(r()-.5),size,size,()=>{
              let sepal='M-.03 0Q-.29 -.12 -.445 -.48L-.42 -.75L-.14 -.96L-.01 -.92L.13 -1.02L.39 -.84L.50 -.59Q.32 -.22 .06 -.01Z';
              paint(a,'M0 .05L-.36 -.24L-.5 -.55L-.44 -.77L-.1 -.94L.15 -1.01L.51 -.79L.54 -.46Q.25 -.07 0 .05Z',ink(shadow,.88));
              paint(a,sepal,color);
              paint(a,'M0 0Q-.11 -.26 -.06 -.67L-.14 -.96L-.42 -.75L-.445 -.48Q-.37 -.24 0 0',ink(pale,.69));
              paint(a,'M-.39 -.74L-.14 -.96L-.01 -.92L.13 -1.02L.36 -.84L.14 -.91L0 -.82L-.12 -.85Z',pale);
              paint(a,'M.01 -.04L.11 -.78L.13 -.42L.36 -.68L.22 -.41L.43 -.46Q.36 -.2 .01 -.04Z',ink(shadow,.26));
              blade(a,0,-.04,-.24,-.44,.048,ink(shadow,.46));blade(a,.09,-.27,.28,-.32,.058,ink(shadow,.53));blade(a,.1,-.21,.11,-.54,.056,pale);
              if(r()>.5)blade(a,-.33,-.69,.17,-.16,.073,ink('#fff8ea',.53));
            })
          }
          oval(a,-.014,.02,.15,.15,shadow);
          oval(a,.033,-.024,.097,.094,value>.28?'#ffde83':'#78c6d4');oval(a,.105,.073,.055,.059,'#e3ffb7');oval(a,-.069,.082,.041,.056,'#fcf0bb');
          oval(a,-.055,-.096,.042,.046,'#ffffea');
        });
        if(r()>.922&&z>.24)dew(a,x+5,y+6,1+r()*3.6)
      }
    })
  }
  function sprig(g,u,v,sz,d,a){
    local(g,u,v,a,sz*d,sz,()=>{
      blade(g,0,0,1,-96,3.7,'#8fad57');
      for(let i=0;i<7;i++){
        let y=-28-9*i;blade(g,0,y,i%2?11:-9,-15,5, i%2?'#f9cd75':'#f4e6af')
      }
    })
  }
  function plants(near){
    const name=near?'foreshore':'backbank';
    const bed=f.memo(name,()=>{
      let a=[],r=rand(name);
      let rows=near?[[528,90,51,99],[620,112,69,125],[725,143,79,151],[812,142,72,151]]:[[-422,170,50,83],[-333,128,50,79],[-253,74,41,74],[-210,32,27,61]];
      for(let [Zc,height,size,step] of rows){
        for(let x=near?-2140:-3750;x<2240;x+=step*(.67+r()*.6)){
          let z=Zc+(r()-.5)*41, w=size*(.66+r()*.66),
            h=height*(.76+.32*sin(.006*x+.008*z)+.28*r());
          if(near){
            h+=71*exp(-((x+940)**2)/71000)+72*exp(-((x-1290)**2)/43500);
            let dip=ease(-220,430,x)*(1-ease(766,1180,x));
            h*=1-.53*dip;w*=1-.2*dip;
            if(Zc<=528&&x>-390&&x<1012)h*=.58;
          }else h+=45*max(0,sin(x/102));
          let seed=floor(100000*r());
          a.push({x,h,z,w,seed,bloom:r()>(near?.16:.21),key:floor(r()*24)})
        }
      }
      if(near)for(let [x,h,z,w,key] of [[-535,147,659,83,6],[-430,114,723,79,1],[420,100,728,73,2],[477,70,745,54,4],[875,104,714,69,1],[952,135,677,78,3]])a.push({x,h,z,w,key,seed:key*653+z,bloom:true});
      return a.sort((l,m)=>l.z-m.z)
    });
    // A painted fill behind the sprays keeps foliage connected to the ground.
    let z0=near?570:-310,z1=near?830:-516;
    let au=crossX(-500,z0),bu=crossX(1700,z0);
    g.save();
    if(!near){
      let m=new Path2D();
      m.moveTo(-200,-50);m.lineTo(1400,-50);
      m.lineTo(...p(crossX(1400,-156),1,-156));m.lineTo(...p(crossX(-200,-156),1,-156));
      m.closePath();g.clip(m)
    }
    if(near)quad(g,p(au,57,z0),p(bu,63,z0),p(bu,-830,z0),p(au,-830,z0),'#173745');
    else quad(g,p(au,92,z0),p(bu,99,z0),p(bu,-159,z0),p(au,-159,z0),'#245950');
    for(let {x,h,z,w,seed,bloom,key} of bed){
      let r=rand(seed),s=scale(x,z),[u,v]=p(x,h,z),sz=s*w;
      if(s<=0||u<-sz*3||u>1200+sz*3||v>1200+sz*2.5||v< -sz*2.5)continue;
      let parent=p(x,0,z),lag=(front-x+154)/468,wake=lag<-.1?0:clamp((lag+.1)*3)*exp(-lag*.79)*sin(7.37*lag),
        breeze=sin(t*1.73+.0033*x+.019*z)+sin(t*2.01+.0046*x-.011*z)*.47;
      let bend=breeze*.037+wake*(near?.18:.128),delta=bend*h*s;
      let stem=[u+delta,v+.5*abs(delta)];
      let tone=near?'#184244':'#266054'; 
      oval(g,u,v+sz*1.04,sz*1.47,sz*1.26,tone);
      stroke(g,parent,stem,near?'#698454':'#65945c',max(.6,sz*.052));
      for(let i=0;i<(near?11:10);i++){
        let id=floor(r()*12),img=f.memo('leaf'+id,()=>leafStudy(id)),
          side=(i%2?1:-1), y=sz*(.21+1.39*r()),dx=side*sz*r()*.67,
          angle=side*((r()-.5)*1.73-.31+bend*.85+.031*sin(t*3.8+i+seed)),
          ds=sz*(.87+.88*r()),el=ds*(.51+.29*r());
        local(g,u+delta*.7+dx,v+y,angle,side,1,()=>{g.drawImage(img,-.042*ds,-el*.5,ds,el)})
      }
      if(seed%5===0)sprig(g,u-sz*.36,v+sz,sz*.016,seed%2?1:-1,.28*sin(x)+bend);
      if(!bloom)continue;
      let head=f.memo('head'+key,()=>blossomStudy(key)),ar=sz*1.17,rot=(r()-.5)*.84+bend*.71;
      local(g,stem[0],stem[1],rot,1,1,()=>{
        g.drawImage(head,-ar,-ar,2*ar,ar*(1.72+.28*r()));
        if(near||sz>53){
          for(let i=0;i<4;i++){
            let x=(r()-.5)*sz,y=(r()-.68)*sz,b=sz*(.017+.022*r()),k=r();
            dew(g,x,y,b);
            let flash=max(0,cos(k*32+t*2.9+bend*4))**31;
            if(flash>.06)star(g,x,y,flash*sz*.12,'#fffbd2',.91*flash,-.17)
          }
        }
      });
    }
    g.restore()
  }


  // Houses stand plumb. Their roofs are level even where the railway descends.
  function cottage(cx,cz,width,height,depth,key){
    let r=rand(key),x0=cx-width*.5,x1=cx+width*.5;
    function b(x,y,z=0){return p(x,y+(x-cx)*pitch,cz+z)}
    if(b(x1,height)[0]<-80||b(x0,height)[0]>1280)return;
    function wall(x,y,w,h,c){quad(g,b(x,y),b(x+w,y),b(x+w,y-h),b(x,y-h),c)}
    let warm=pick(['#efd49c','#f3daaf','#edcb98','#ffdfae','#edbf7b'],r),
      tile=pick(['#4c6872','#3e6a72','#457980','#ad6557','#ad6252'],r);
    let x2=E>cx?x1:x0,roof=height*.19;
    poly(g,[b(x2,-74),b(x2,height),b(x2,height+roof,-.5*depth),b(x2,height,-depth),b(x2,-74,-depth)],'#9c8d75');
    wall(x0,height,width,height+190,warm);
    if(abs(E-cx)>560){
      let skirt=E>cx?x1:x0;
      for(let i=0;i<2;i++)for(let j=0;j<2;j++){
        let top=height-20-85*i,z=-62-78*j;
        quad(g,b(skirt,top,z),b(skirt,top,z-39),b(skirt,top-40,z-39),b(skirt,top-40,z),'#586361');
        stroke(g,b(skirt,top+2,z+3),b(skirt,top+2,z-44),'#e8bf84',2.2);
        stroke(g,b(skirt,top-39,z+3),b(skirt,top-39,z-44),'#6b5648',2.8)
      }
    }
    for(let i=0;i<3;i++){
      let y=height-18-i*89;
      for(let j=0;j<3;j++){
        let x=x0+width*(.074+j*.31),w=width*.181;
        wall(x-4,y+5,w+8,51,'#f8ebcb');
        wall(x,y,w,43,'#435f67');
        wall(x+3,y-5,w*.43,34,i===1?'#83a8a0':'#728783');
        wall(x+w*.475,y,w*.045,43,'#ffe4a6');
        wall(x-5,y-41,w+9,5,'#655b55');
        wall(x-7,y+8,w+11,4,tile);
        if(r()<.55)wall(x+w*.62,y-8,w*.18,31,'#ffda8b')
      }
      wall(x0,y-57,width,4,'#b47e5f');
      wall(x0,y-65,width,7,tile);
    }
    let back=b(x0-18,height+roof,-depth*.5),top=b(x1+18,height+roof,-depth*.5),
      lip=b(x1+18,height-4,16),low=b(x0-18,height-4,16);
    quad(g,back,top,lip,low,tile);
    for(let i=0;i<29;i++)stroke(g,lerp(back,top,i/29),lerp(low,lip,i/29),ink('#d8e6c4',.36),1.3);
    stroke(g,low,lip,'#354c56',8);stroke(g,back,top,'#ffe4af',4);
    if(r()<.67){
      let a=x0+width*.26;
      stroke(g,b(a,height+roof,-depth*.5),b(a,height+roof+97,-depth*.5),'#3e5d61',2);
      for(let i=0;i<3;i++)stroke(g,b(a-21+i*5,height+roof+80+i*8,-depth*.5),b(a+25-i*7,height+roof+80+i*8,-depth*.5),'#3e5d61',1.7)
    }
  }
  function treePlate(key){
    let r=rand(key+883);
    return surface(626,744,(a)=>{
      const trunk='#24464a';
      for(let i=0;i<15;i++){
        let x=(r()-.5)*403,dh=320+r()*235;
        ribbon(a,u=>[307+x*u*u+cos(PI*u)*8,739-u*dh],u=>(33*(1-u)+5)*(.58+.47*i/15),trunk,7)
      }
      for(let j=0;j<39;j++){
        let x=128+r()*365,y=114+r()*316+abs(x-342)*.39,s=49+r()*66;
        for(let i=0;i<46;i++){
          let q=r()*TAU,k=r(),u=x+cos(q)*k*s,v=y+.67*sin(q)*k*s;
          let col=pick(['#18494b','#195854','#22685c','#377766','#356e5a'],r);
          oval(a,u,v,12+r()*33,10+r()*24,col)
        }
        for(let i=0;i<205;i++){
          let q=r()*TAU,k=r(),u=x+cos(q)*k*s,v=y+sin(q)*k*s*.78;
          let color=(v-y-(u-x)*.3)/s,lit=clamp((.62-color)*.65+.27*(r()-.5)-(y-200)*.0011);
          let col=lit>.63?tint('#4b8a61','#bdd56f',(lit-.63)*2.7):tint('#19484b','#5e9a62',lit*1.5);
          blade(a,u,v,3+20*r(),-5-14*r(),5+14*r(),col)
        }
      }
    })
  }
  function hills(){
    for(let i=0;i<12;i++){
      let x=-3210+i*422;
      if((x>-840&&x<700)||x>1510)continue;
      cottage(x,-1120-98*sin(x),362,164+69*sin(x*17),255,i+2861)
    }
    for(let [x,z,s,k] of [[-2940,-890,1.6,1],[-2500,-825,1.65,3],[-1550,-850,1.09,2],[-20,-745,.48,1],[885,-868,.54,2],[1692,-870,1.23,1],[2100,-920,1.55,2]]){
      let [u,v]=p(x,-101,z),w=scale(x,z)*s;
      if(u<-400*w||u>1200+400*w)continue;
      g.drawImage(f.memo('canopy'+k,()=>treePlate(k)),u-313*w,v-744*w,626*w,744*w)
    }
    for(let [i,x] of [-2560,-2210,-1870,-1460,1430,1810].entries())cottage(x,-674,331,332+74*sin(i*14),228,i+422);
    let z=-486,l=crossX(-50,z),r=crossX(1280,z);
    quad(g,p(l,58,z),p(r,58,z),p(r,-185,z),p(l,-185,z),'#346960');
    for(let i=-22;i<=15;i++){
      let x=i*157,n=p(x,146,z);
      if(n[0]<-200||n[0]>1450)continue;
      stroke(g,p(x,-10,z),n,'#385966',6);
      stroke(g,n,p(x,146,z-6),'#fff5c2',2);
      stroke(g,n,p(x+158,146,z),'#537878',4.3);
      stroke(g,p(x,114,z),p(x+158,114,z),'#537878',2.1);
    }
  }
  // Porcelain insulators and the catenary. The pickup uses the very same sag function.
  const pitchspan=1330,loPost=-1410;
  function sag(x){let a=(x-loPost)/pitchspan;a-=floor(a);return 4*a*(1-a)}
  function wireHeight(x){return 516-sag(x)*15}
  function catenary(){
    for(let i=-2;i<=2;i++){
      let x=loPost+i*pitchspan,z=-184;
      if(p(x,0,z)[0]<-190||p(x,0,z)[0]>1510)continue;
      let tip=663+19*sin(i+23);
      let sl=scale(x,z),w=sl*16.8;
      stroke(g,p(x,-18,z),p(x,tip,z),'#2b4248',w);
      stroke(g,p(x+5,-18,z),p(x+5,tip,z),'#977456',w*.49);
      stroke(g,p(x+9,-18,z),p(x+9,tip,z),'#f6bf6e',w*.13);
      for(let y of [63,88,287,423,501,537,599,tip-12])stroke(g,p(x,y,z),p(x,y+7,z),'#344750',w*1.22);
      for(let y of [86,117,148])stroke(g,p(x,y,z),p(x,y+15,z),P.brick,w*1.09);
      stroke(g,p(x,554,z-32),p(x,554,15),'#33464a',6.4*sl);
      stroke(g,p(x,497,z),p(x,554,-45),'#394655',4.2*sl);
      stroke(g,p(x,627,z),p(x,554,15),'#314752',2*sl);
      stroke(g,p(x,554,0),p(x,516,0),'#34454f',2.6*sl);
      stroke(g,p(x-57,tip-47,z),p(x+57,tip-47+114*pitch,z),'#34454f',6.1*sl);
      for(let w of [-42,-21,18,41]){
        let h=tip-35+(w+57)*pitch;
        stroke(g,p(x+w,h-13,z),p(x+w,h+6,z),'#34454f',3.8*sl);
        for(let j=0;j<2;j++)oval(g,...p(x+w,h-j*4,z),4.5*sl,2.2*sl,j?'#8cae9f':'#edf7ce')
      }
      for(let j=0;j<5;j++)oval(g,...p(x,548-j*4,0),6*sl,2.56*sl,j%2?'#304653':'#93b9b3');
      let r=rand(18498+i);
      for(let j=0;j<35;j++){
        let y=90+j*5,q=sin(y*.093);
        blade(g,...p(x+q*9,y,z+6),sl*q*(11+10*r()),-9*sl,8*sl,j%3?'#609651':'#9fbc58')
      }
    }
    for(let k=0;k<5;k++){
      let z=[0,0,-186,-187,-178][k],pts=[];
      for(let i=-2;i<3;i++)for(let j=0;j<42;j++){
        let x=loPost+pitchspan*(i+j/42)+(k>1?(k-3)*36:0);
        let u=p(x,0,z)[0];if(u<-370||u>1600||scale(x,z)<=0)continue;
        let y=k===0?wireHeight(x):k===1?554-33*sag(x):663+19*mix(sin(i+23),sin(i+24),j/42)-35+(k-3)*15-(36+k*6)*4*(j/42)*(1-j/42);
        pts.push(p(x,y,z));
        if(k===1&&j%7===0)stroke(g,p(x,y,z),p(x,wireHeight(x),z),'#324957',1.05)
      }
      path(g,pts,ink('#27364b',k<2?.9:.69),[2.36,1.4,1.55,1.3,1][k])
    }
  }


  function paving(){
    let W=6020,M=868;
    return surface(W,M,(a)=>{
      let r=rand('burnt ochre');
      rect(a,0,0,W,M,'#3d6685');
      for(let j=0;j<21;j++)for(let i=-1;i<60;i++){
        let x=111*(i+(j%2)*.5),y=j*43,w=109,h=40;
        let c=pick(['#d7904f','#e3ab67','#d8a160','#eeb572','#c28d59','#cf9358','#edb564'],r);
        let cb=tint(c,'#769ba8',.15+.32*r());
        let mask=poly(a,[[x+r()*5,y+2],[x+w-3,y],[x+w,y+h-3],[x+w-4,y+h],[x+1,y+h-r()*3]],cb);
        clip(a,mask,()=>{
          for(let l=0;l<21;l++){
            let u=x-17+r()*133,v=y+r()*43;
            blade(a,u,v,9+r()*61,r()*3-1.5,1+r()**2*12,ink(r()<.35?'#7f6f5f':r()<.5?'#ffe19f':P.brick,.14+r()*.39))
          }
        });
        line(a,x+2,y+1,x+w-4,y+1,'#f8d699',1.4+r()*1.6);
        line(a,x+w-2,y+2,x+w-2,y+h-4,'#efd4a2',1.4)
      }
      for(let i=0;i<3100;i++){
        let x=r()*W,y=r()*M,w=r()**4;
        blade(a,x,y,20+w*99,r()*5-2,1+w*10,ink(r()<.62?'#b8e1cd':'#3372a3',.12+.33*r()))
      }
      brayer(a,W,M,727,33000)
    })
  }
  function pathPool(cx,cz,rx,rz,seed){
    let pts=[];
    let r=rand(seed);
    for(let i=0;i<55;i++){
      let u=i/55*TAU,dr=.9+.2*r()+.089*sin(u*5+cx);
      pts.push(p(cx+rx*cos(u)*dr,0,cz+rz*sin(u)*dr))
    }
    let m=new Path2D();m.moveTo(...pts[0]);for(let v of pts.slice(1))m.lineTo(...v);m.closePath();
    return m
  }
  function road(){
    let img=f.memo('bricks',paving);
    const x0=-3520,z0=-255;
    // Local crop to the rails keeps the paving faces small at the lens.
    let bits=[],src=[],faces=[];
    for(let j=0;j<=10;j++){
      let v=j/10,z=z0+v*img.height;
      for(let i=0;i<=30;i++){
        let x=clamp(crossX(-133+i*49,z),x0,x0+img.width),k=bits.length;
        src.push([x-x0,z-z0]);bits.push(p(x,0,z));
        if(i&&j)faces.push([k-32,k-31,k],[k-32,k,k-1])
      }
    }
    C.mesh(g,img,src,bits,faces,{bleed:.7});
    let pools=new Path2D(),r=rand(672);
    let lanes=[[-146,19],[3,36],[155,58],[258,73],[374,41],[446,23]];
    for(let [z,w] of lanes){
      for(let i=-12;i<8;i++){
        let x=i*302+r()*154,len=106+r()*190,cz=z+44*r();
        let [u,v]=p(x,0,cz),seed=r()*599;
        if(u<-len*3||u>1200+len*2||v>1550)continue;
        let shape=pathPool(x,cz,len,w,seed);
        pools.addPath(shape);
        let fill=grad(g,...p(x,0,cz-w),...p(x,0,cz+w),'#a6dfd8ac','#ceedd9b3','#76bccaac');
        paint(g,shape,fill,'#608987',1.8);
        C.broken(g,shape,'#fff4bd',1.47,34,19,i*3);
      }
    }
    // Specular light and inverted reflections in the water.
    g.save();g.clip(pools);
    for(let i=-1;i<3;i++){
      let x=loPost+i*pitchspan,z=-184;
      stroke(g,p(x,0,z),p(x,-654,z),'#21466878',13*scale(x,z));
      stroke(g,p(x,-550,z),p(x,-550,11),'#1e36685d',5)
    }
    let sunX=600+F*tan(theta+(1796-2200)/1650);
    stain(g,sunX,845,197,460,-.17,'#fffab1',.6*light);
    let ghost=(s,h,z)=>p(front+s*co-h*si,-h/co,z);
    // The mirror is sampled on wind-rippled strips, never copied from a past frame.
    const reflected=surface(900,900,a=>{
      a.scale(.75,.75);
      quad(a,ghost(-N,0,120),ghost(0,0,120),ghost(0,69,120),ghost(-N,69,120),'#263452');
      for(let k=0;k<2;k++){
        let end=k?-N:0;
        if(k?front-N*co<E:front>E)continue;
        let map=(u,v)=>ghost(end,324-v*259,120-u*240);
        quad(a,map(0,1),map(1,1),ghost(end,0,-120),ghost(end,0,120),'#233452');
        plate(a,f.memo('coach'+(k+1),()=>faceArt(k===1)),map,7,2)
      }
      plate(a,f.memo('coach0',sideArt),(u,v)=>ghost(-N+18+wallW*u,324-v*259,120),13,3)
    });
    g.save();
    let rr=rand('ripples');
    for(let i=250;i<1200;){
      let h=1+floor(rr()**2*7),wobble=sin(i*.078+t*2.6)+.7*sin(i*.27-t*2.2);
      let dx=(rr()-.5)*18+4*wobble,dy=(rr()-.5)*7+2.5*wobble;
      g.globalAlpha=.32+.41*rr();
      g.drawImage(reflected,0,.75*(i+dy),900,h*.75,dx,i,1200,h+.4);
      i+=h
    }
    g.restore();
    for(let i=0;i<1320;i++){
      let x=(r()*1680)-200,y=400+816*r(),size=4+r()**3*86,u=sin(t*2.2+i*26),
        hue=abs(x-sunX)<186?'#fff9c4':i%3?'#fff7cf':'#4f899a';
      blade(g,x+5*u,y,size,u+1,r()*3.5,ink(hue,.16+r()*.58))
    }
    for(let z of [-72,72]){
      const [x,y]=ghost(0,126,z);
      stain(g,x,y,25,154,-.1,'#ffdc65',.75);
      for(let i=0;i<24;i++)blade(g,x-23+r()*17,y-69+r()*113,r()*40+9,1,r()*6,'#fffdcaa5')
    }
    g.restore();
    // A broken wet edge survives for a second after the last axle.
    for(let i=-73;i<44;i++){
      let x=i*44,age=(front-649*co-x)/426;
      if(age<0||age>1.6)continue;
      let r=rand('d'+i),strength=(1-age/1.6);
      let st=p(x-24,0,124),ep=p(x+31,0,124);
      stroke(g,st,ep,ink('#3086ca',strength*.79),4.2);
      for(let j=0;j<6;j++){
        let u=x+22-r()*39,z=125+age*14+r()*17;
        stroke(g,p(u,0,z),p(u+11+r()*19,0,z+sin(u*3)),ink(j%2?'#e6fff0':'#64cbe0',strength),.61+2.9*r())
      }
    }
    // Cast shadow, running edge, rail groove.
    quad(g,car(-N-27,0,-120),car(5,0,-112),car(6,0,192),car(-N-65,0,196),'#29295a41');
    quad(g,car(-N+6,0,-120),car(2,0,-117),car(-8,0,122),car(-N+5,0,122),'#202a45ab');
    for(let z of [-81,81]){
      let l=crossX(-140,z),r=crossX(1360,z);
      for(let [q,w,c] of [[-11,24,'#284257'],[-8,6,'#171f3c'],[-1,10,'#83a0aa'],[0,5,'#f7f3c7'],[6,3,'#578ca8'],[10,2,'#f6db91']]){
        quad(g,p(l,0,z+q),p(r,0,z+q),p(r,0,z+q+w),p(l,0,z+q+w),c)
      }
      for(let i=-25;i<18;i++){
        let x=i*146,u=p(x,0,z+16);
        if(u[0]<-160||u[0]>1300)continue;
        stroke(g,p(x,0,z+9),p(x+32,0,z+9),'#2d4662',3.1);
        stroke(g,p(x+3,0,z+9),p(x+14,0,z+9),'#fdd182',1.97);
      }
    }
    // The last raindrops leave expanding, elliptical marks.
    let drops=rand('rings');
    for(let i=0;i<204;i++){
      let x=-2410+drops()*3980,z=122+302*drops(),time=drops()*1.7-1,
        dt=t-time;
      if(dt<0||dt>1)continue;
      let l=(.17+dt**.59)*39;
      for(let j of [.66,1]){
        let pts=[];
        for(let k=0;k<=32;k++)pts.push(p(x+l*j*cos(k*PI/16),.6,z+l*j*sin(k*PI/16)));
        path(g,pts,ink(j===1?'#fffad3':'#3d75a0',.92*(1-dt)),1.6)
      }
    }
  }

  function curb(){
    const z=-155;
    let x0=crossX(-100,z),x1=crossX(1300,z);
    quad(g,p(x0,0,z),p(x1,0,z),p(x1,19,z),p(x0,19,z),'#354e50');
    quad(g,p(x0,20,z-23),p(x1,20,z-23),p(x1,19,z),p(x0,19,z),'#edbe7a');
    stroke(g,p(x0,19,z),p(x1,19,z),'#ffefba',2.13);
    for(let i=-32;i<=24;i++){
      let x=i*123,r=rand(i+19282);
      if(x<x0-123||x>x1+133)continue;
      stroke(g,p(x,19,z),p(x,1,z),'#273d4d',3.4);
      stroke(g,p(x,1,z),p(x+125,1,z),'#213b4f',3.2);
      stroke(g,p(x+1,14,z),p(x+51,14,z),'#677969',2.22);
      for(let j=0;j<26;j++){
        let u=x+123*r(),s=scale(u,z),dir=2*r()-1;
        blade(g,...p(u,16,z-8),dir*27*s,-s*r()**2*46,s*(1+7*r()),pick(['#96b567','#457457','#3b7356','#74a862','#355854'],r))
      }
    }
  }

  // The train has left. Drops shaken free from the low wire land between the rails.
  // Both the splash and the ring keep the same point of impact on the pitched plane.
  function lastDrops(){
    for(let [x,hit,strength] of [[-602,1.29,.74],[-18,2.08,.8],[448,8.92,.71],[730,9.26,1],[933,9.59,.64]]){
      let h=wireHeight(x),height=scale(x,0),start=hit-.94,age=t-hit;
      let k=clamp((t-start)/.94),w=4.8*strength*height*ease(start-.33,start,t);
      if(w<.05||age>=1.23)continue;
      if(age<0){
        let loc=p(x,h*(1-k*k)-3,0);
        local(g,...loc,0,w,w*(1+.55*k),()=>{
          paint(g,'M0 -2.1Q-.2 -1.1 -.82 -.48A.95 .95 0 1 0 .83 -.48Q.2 -1.1 0 -2.1Z',
            grad(g,0,-1,0,.78,'#c2f0de77','#387aa0','#e9ffff'), '#e3fffa',.22);
          oval(g,-.28,-.3,.19,.31,'#ffffff')
        });
        star(g,...loc,w*2.1,'#fffce1',.72+.24*cos(t*25),-.13)
      }else{
        let u=clamp(age/1.23),q=1-u**1.3,radius=124*strength*sqrt(u);
        for(let j=0;j<3;j++){
          let radiusJ=radius*(1-.19*j),ring=[];
          if(radiusJ<2)continue;
          for(let k=0;k<=72;k++){
            let a=k/72*TAU;
            ring.push(p(x+cos(a)*radiusJ,.2,sin(a)*radiusJ*.87))
          }
          let width=(j?1.62:2.54)*q;
          path(g,ring,ink('#2672a0',q*.89),width*1.71);
          path(g,ring.slice(2,31),ink('#fafff5',q),width);
          path(g,ring.slice(34,51),ink('#fffdd6',q*.88),width);
          if(j===0)star(g,...ring[32],10*q,'#fffbd0',q)
        }
        let r=rand(x);
        for(let j=0;j<13;j++){
          let a=TAU*r(),d=age*(31+132*r()),h=age*(100+186*r())-age*age*761;
          if(h<0)continue;
          let [u,v]=p(x+cos(a)*d,h,sin(a)*d);
          oval(g,u,v,1+r(),2+r(),'#f8ffe2',a)
        }
        star(g,...p(x,1,0),31*exp(-age*8),'#fffed3',.89)
      }
    }
  }


  // The carriage is a collection of painted faces in its own sloping frame.
  // Glass is painted last and moves relative to its frame.
  const wallW=N-36,wallH=259,dark='#153c4a',rubber='#202e46';
  const cabin=[
    [10,48,'other'],[70,45,'door'],[121,45,'door'],
    [181,70,'sea'],[261,70,'cap'],[341,70,'woman'],[421,70,'sea'],[501,70,'girl'],
    [586,45,'door'],[637,45,'door'],[694,48,'driver']
  ];
  function person(a,x,y,s,kind){
    let driver=kind==='driver',cap=driver||kind==='cap',woman=kind==='woman'||kind==='girl';
    local(a,x,y,0,s,s,()=>{
      let skin=driver?'#d1946a':woman?'#ffbc88':'#ca926b',hair='#232f43';
      if(woman)paint(a,'M-11 -20Q-30 -21 -26 -5Q-27 9 -40 16Q-18 18 -9 4Z',hair);
      paint(a,'M-8 -14L11 -15Q13 -8 12 -4L16 1L12 3Q12 11 8 12L4 12L4 20L-10 17L-9 5Z',skin);
      paint(a,'M-13 7Q-24 -7 -14 -18Q-2 -29 11 -17L14 -11L6 -13L3 -6L-3 -4L-5 2L-9 6Z',hair);
      oval(a,-5,1,3,4,skin);
      paint(a,'M-9 14Q-24 17 -28 53L26 52L19 26Q13 18 4 18L-1 22Z',driver?'#253a51':kind==='girl'?'#d86a50':woman?'#a7555a':'#345d68');
      paint(a,'M-11 14L-1 24L4 17L8 22L-1 31L-13 20Z',driver?'#f3f2cc':'#edaf63');
      if(cap){
        paint(a,'M-19 -13L-20 -21Q-4 -27 12 -21L15 -15L23 -12L11 -11L-13 -10Z',driver?'#233045':'#a16c49');
        blade(a,-15,-15,30,.1,2.8,'#dca968')
      }
      if(woman)oval(a,-18,-12,3.5,3.5,'#ffc65d');
      line(a,7,-3,10,-2,'#3e3342',1.18)
    })
  }
  function glass(a,x,y,w,h,who,key,face){
    const frame=rect(a,x-3,y-3,w+6,h+6,'#9f7c49',8,'#fffadc',1.41);
    rect(a,x-2,y-2,w+4,h+4,'#44535a',7);
    const m=rect(a,x,y,w,h,grad(a,x,y,x+w,y+h,'#163f56','#376577','#81bbb0'),5);
    clip(a,m,()=>{
      let r=rand(141+key);
      rect(a,x,y,w,h*.38,grad(a,x,y,x,y+h*.4,'#2b4455','#634f49','#c6925a'));
      rect(a,x+7,y+6,w-16,4,'#ffca76',1.3);
      rect(a,x+11,y+6,w-25,2,'#fff2c7',1.3);
      rect(a,x+4,y+34,w-12,h-42,grad(a,x,y+33,x,y+h-4,'#eda965','#e5c487','#7daa9b'),2,'#1e3d42',6);
      rect(a,x+w*.65,y+38,5,h,'#455d58');
      rect(a,x-6,y+h-22,w+14,34,'#274652');
      if(who==='door')rect(a,x+w*.7,y+23,3,h-37,'#f7c98f');
      if(who!=='door'&&who!=='sea'&&who!=='other'){
        let s=who==='girl'?.77:who==='driver'?1.09:1;
        if(who!=='driver')person(a,x+w*.51,y+h-32,s*(who==='girl'?-1:1),who);
        if(who==='driver')rect(a,x+w*.69,y+h-26,w*.5,33,'#22384a')
      }
      rect(a,x,y,w,h,grad(a,x,y,x+w,y+h,'#439cae88','#3e84a934','#3b53903d','#16344456'));
      let l=x+(key%2===0?.28:.67)*w;
      if(!face&&who!=='driver'&&who!=='other'){
        line(a,l,y+20,l,y+40,'#2a3c4a',1.7);
        oval(a,l,y+42,5.4,6.2,null,0,'#fff9bb',1.69)
      }
      for(let i=0;i<49;i++){
        let u=x+r()*w,v=y+r()*h;
        blade(a,u,v,.2,r()**3*6,.45+r()*1.6,ink('#cefff0',.18+r()*.51))
      }
      if(!face){
        rect(a,x,y+22,w,5,'#405561');
        rect(a,x,y+25,w,1.5,'#f0ce8c')
      }
      blade(a,x+4,y+2,w*.13,h-9,1.77,'#fffbe772');
      blade(a,x+w-1,y+4,-w*.64,h-7,w*.17,'#adfff227');
    });
    line(a,x+2,y+h+2,x+w-2,y+h+2,'#f7dfae',2.3);
  }
  function bands(a,w,end){
    rect(a,0,0,w,wallH,grad(a,0,0,0,wallH,P.verdigris,'#219c87','#257e78','#145864'));
    rect(a,0,0,w,13,'#16515a');
    rect(a,0,4,w,3,'#89e5be');
    rect(a,0,15,w,139,grad(a,0,18,0,154,'#daa869','#fae1a8','#fff2c3','#ffd799'));
    rect(a,0,14,w,2,'#fbf4ca');
    rect(a,0,146,w,3,'#c08545');
    rect(a,0,150,w,6,'#fff1b6');
    rect(a,0,156,w,4,'#006e68');
    rect(a,0,160,w,36,grad(a,0,160,0,195,P.verdigris,'#2aa287','#168e7e'));
    rect(a,0,170,w,4,'#ffc664');
    rect(a,0,177,w,1.7,'#ffce66');
    rect(a,0,225,w,2,'#1a6968');
    rect(a,0,239,w,8,'#1b5054');
    rect(a,0,240,w,2,'#84b896');
    rect(a,0,247,w,12,dark);
    rect(a,0,249,w,2.5,'#2f6372');
    let r=rand('carriage'+w);
    for(let i=0;i<w*.71;i++){
      let x=r()*w,y=161+r()*74;
      blade(a,x,y,r()**3*32,1-r()*3,r()**2*7,ink(r()<.5?'#c7efae':'#133853',.04+r()*.15))
    }
    for(let x=6;x<w;x+=11){
      for(let y of [10,151,232,244]){
        oval(a,x,y,.91,.9,'#163b4967');oval(a,x+.13,y-.62,.65,.51,'#f4fcb88a')
      }
    }
  }
  function seal(a,x,y,size){
    local(a,x,y,0,size,size,()=>{
      oval(a,0,0,25,25,'#105769',0,'#f7cb6f',2);
      oval(a,0,0,21.5,21.5,null,0,'#e0d78b',1.1);
      for(let j=0;j<4;j++) {
        a.rotate(PI/2);paint(a,'M0 -3 Q-14 -13 -6 -17L0 -16L5 -18Q14 -13 0 -3Z','#fcd57c')
      }
      oval(a,0,0,3,3,'#ffefe6')
    })
  }
  function sideArt(){
    return surface(wallW*2,wallH*2,(a)=>{
      a.scale(2,2);bands(a,wallW,false);
      for(let start of [63,579]){
        rect(a,start,19,110,235,'#255863',4,'#ffe1a5',2.2);
        for(let i of [0,1]){
          let u=start+3+52*i;
          rect(a,u,21,51,226,'#226f6a',1,'#173f4d',2);
          rect(a,u+1,22,49,124,'#e9c38a',1);
          rect(a,u+4,152,43,79,'#219181',3,'#104653',1.8);
          rect(a,u+6,157,38,71,grad(a,0,157,0,222,'#3ab296','#186a66'));
          rect(a,u,170,50,3,'#ffcb71');
          rect(a,u+(i?5:41),139,3.5,20,'#fff0b7',2,'#745a47',.9)
        }
      }
      for(let [x,w,k] of cabin)glass(a,x,31,w,k==='door'?107:109,k,x,false);
      for(let x of [55,174,575,691]){
        rect(a,x,139,4.3,88,'#293f4e',2);
        rect(a,x,145,3.2,78,'#f9dd99',1.4)
      }
      for(let x of [17,710]){
        rect(a,x,188,26,37,'#124556',2,'#95c197',1.4);
        for(let i=0;i<6;i++)rect(a,x+2,191+5*i,22,2.8,'#47998a')
      }
      for(let x of [218,296,457,535]){
        rect(a,x-31,188,62,39,'#1b8578',4,'#195a61',1.6);
        rect(a,x-28,191,56,32,grad(a,x,191,x,223,'#15766a','#239482'))
      }
      seal(a,376,199,.98);
      for(let i of [-1,1])for(let j=0;j<3;j++)blade(a,376+i*(22+j),192+j*6,i*(19-j*4),0,3.8,'#f7c66a');
      brayer(a,wallW,wallH,815,6100,'#fffabc','#19224e');
      rect(a,0,0,wallW,31,grad(a,0,0,0,31,'#122f45a7','#10294200'))
    })
  }
  function roundLamp(a,x,y,r,red){
    for(let [s,c] of [[1.13,'#174354'],[1.03,'#f6cd78'],[.87,'#663e3d'],[.74,red?'#fb5b4c':'#ffbd55'],[.57,red?'#ff9f75':'#fffad8']])oval(a,x,y,r*s,r*s,c);
    if(!red)stain(a,x,y,r*1.97,r*1.97,0,'#fff3a5',.56);
    oval(a,x-r*.19,y-r*.18,r*.3,r*.23,red?'#ffe0c4':'#ffffed')
  }
  function faceArt(rear){
    return surface(480,wallH*2,(a)=>{
      a.scale(2,2);bands(a,240,true);
      for(let i=0;i<3;i++)glass(a,13+74*i,36,66,104,(!rear&&i===0)?'driver':'sea',i+1,true);
      for(let x of [5,233]){
        rect(a,x,21,3,195,'#193f48',2);
        rect(a,x,29,2,183,'#fdd684',2)
      }
      rect(a,89,5,62,25,'#22615c',7,'#f2c778',2.2);
      for(let i=0;i<4;i++)rect(a,97,10+i*4,46,2,'#133f48');
      for(let x of [45,195]){
        roundLamp(a,x,190,17,rear);
        rect(a,x-15,213,30,10,'#1b5559',4,'#ffdfa5',1.08);
        rect(a,x-9,216,18,3,'#e98a43',1)
      }
      seal(a,120,190,.95);
      for(let s of [-1,1]){
        for(let i=0;i<4;i++)blade(a,120+s*24,179+i*5,s*(23-i*3),0,3.6,'#fbd26d');
        rect(a,120+s*30-10,222,18,4,'#9b6c4a',1.5,'#4d5449',1)
      }
      rect(a,87,237,66,23,dark,3,'#283047',4);
      brayer(a,240,wallH,631,2000);
    })
  }
  function dynamicPlate(kind){
    let rear=kind===2,w=kind?240:wallW;
    const body=f.memo('coach'+kind,()=>kind?faceArt(rear):sideArt());
    return surface(w*2,wallH*2,(a)=>{
      a.drawImage(body,0,0);a.scale(2,2);
      a.save();let lights=new Path2D();
      if(kind)for(let i=0;i<3;i++)lights.roundRect(13+74*i,36,66,104,5);
      else for(let [x,b,k] of cabin)lights.roundRect(x,31,b,k==='door'?107:109,5);
      a.clip(lights);
      // A single driver inside the cabin. Intersect the eye ray with each glass
      // plane, so the face vanishes behind the corner post before the side view.
      if(!rear){
        let eye=(E-front)*co-(alt+pitch*(E-X))*si;
        let xRay=eye+47,dx=115*xRay/1345;
        let px=kind?(xRay>0?115-47*1345/xRay:-200):wallW+18-47+dx;
        if(kind?px>-21&&px<155:px>682&&px<785){
          a.save();
          let region=new Path2D();region.rect(kind?5:693,31,kind?152:51,104);a.clip(region);
          a.globalAlpha=.9;
          person(a,px,98,1.03,'driver');
          rect(a,kind?8:694,116,kind?147:48,20,'#1f3c48c8');
          a.restore()
        }
      }
      let skirt=grad(a,0,26,0,142,'#94f3ea42','#7cd8ef12','#f8deb432','#223d5072');
      rect(a,0,0,w,158,skirt);
      let offset=kind?front*.13:front*.62;
      for(let i=-10;i<14;i++){
        let x=-offset+i*219+38*sin(12*i);
        if(x<-160||x>w+130)continue;
        for(let [k,l,b] of [[0,38,.19],[45,7,.32],[59,11,.16],[81,3,.27]]){
          let xx=x+k;
          poly(a,[[xx,4],[xx+l,4],[xx+l-88,150],[xx-88,150]],ink('#e6fff4',b))
        }
        blade(a,x,60,166,18,4.9,'#eefff137')
      }
      if(kind&&!rear)for(let i=0;i<3;i++){
        let x=46+74*i,ang=-.62+1.18*max(0,sin(t*3.8-.3))*(1-wait(1.9,2.8));
        let d=[sin(ang),-cos(ang)];
        line(a,x-5,142,x+24*d[0],142+24*d[1],'#284653',2.7);
        line(a,x+12*d[0],142+12*d[1],x+67*d[0],142+67*d[1],'#213748',2.4)
      }
      a.restore();
      if(!kind){
        for(let i=-3;i<4;i++){
          let x=-(front-loPost-i*pitchspan)+N-28;
          if(x<-100||x>w+96)continue;
          poly(a,[[x-34,0],[x+3,0],[x-50,wallH],[x-77,wallH]],'#22334827')
        }
      }
    })
  }


  function wheel(s,z){
    function disc(r,c,d){
      let a=[];
      for(let j=0;j<38;j++)a.push(car(s+r*cos(j*TAU/38),R+r*sin(j*TAU/38),z+d));
      poly(g,a,c)
    }
    if(z<0){disc(R,'#19273b',0);return}
    disc(R,'#142037',-4);
    disc(R,'#576488',1);
    disc(29,'#a39faa',2);
    disc(26,'#202b4d',2);
    disc(22,'#4b4581',3);
    disc(19,'#242d49',3);
    for(let j=0;j<6;j++){
      let a=-angle+j*PI/3,s1=cos(a),h1=sin(a);
      stroke(g,car(s+s1*9,R+h1*9,z+5),car(s+s1*21,R+h1*21,z+5),'#717398',2.9)
    }
    disc(12,P.iris,6);disc(8,'#ac9adb',7);disc(5,'#50447b',8);
    stroke(g,car(s-3,R+4,z+8),car(s+2,R+6,z+8),'#ffe5b8',1.35);
  }
  function wetBrush(){
    const random=rand(4921);
    // The brayer steps outward at each completed revolution. The rail-facing edge
    // stays in contact, while the cobalt tip migrates across the wet paving.
    for(let s of [-649,-571,-217,-139]){
      let distance=wet,swash=(u,i)=>car(s+19-(129+i*12)*u,.4,88+i*3+(distance+i*.83)*sin(PI*u*.78)+u*3);
      let color=['#144880','#3265be','#469edf','#9beedc','#ffffd3'];
      for(let j=0;j<5;j++){
        let d=j===0?.02:j*.6+.5;
        const w=(u)=>(j<2?8.4:j<4?4.87:2.2)*max(0,sin(PI*u))**.77;
        ribbon(g,u=>swash(u,d),w,color[j],14);
      }
      for(let i=0;i<16;i++){
        let u=random(),a=swash(u,2+random()*5),b=swash(u+.04+random()*.19,2+random()*6);
        blade(g,a[0],a[1],b[0]-a[0],b[1]-a[1],random()*3+1,pick([P.rail,'#ddffff','#6ed6da'],random))
      }
      // Tiny fans are released from the earlier wheel contact, then fall back.
      for(let j=0;j<16;j++){
        let phase=random(),age=(t+phase)%.225,
          h0=160+245*random(),v0=48+180*random(),z=88+age*(53+random()*205);
        let h=age*h0-1530*age*age,droplet=random();
        if(h<0)continue;
        let x=progress(t-age)+s*co+age*v0,[u,v]=p(x,h,z);
        let r=(1-age/.225)*(2.8+1.33*droplet);
        blade(g,u,v,r*1.3,r*(-1.38+18*age),r,ink(j%3===0?'#408fe1':'#f0ffe0',.8))
      }
    }
  }
  function bogies(){
    let ws=[-649,-571,-217,-139],hull='#182d3c';
    for(let s of ws)wheel(s,-81);
    for(let [a,b,h,l,z,c] of [
      [-736,-35,72,37,50,hull],[-732,-42,77,47,97,'#173849'],
      [-532,-270,55,22,94,'#303b51'],[-424,-317,53,26,99,'#434659']
    ])quad(g,car(a,h,z),car(b,h,z),car(b,l,z),car(a,l,z),c);
    for(let i=0;i<7;i++)stroke(g,car(-519+i*11,44,101),car(-518+i*11,28,101),'#5e6979',3);
    for(let s of ws)wheel(s,81);
    for(let s of [-610,-178]){
      let a=car(s-55,55,98),b=car(s+55,55,98);
      stroke(g,a,b,'#232742',11);stroke(g,a,b,'#51617b',3);
      for(let j=0;j<5;j++)stroke(g,car(s-9,27+j*5,101),car(s+9,27+j*5,101),j%2?'#636f86':'#303652',4)
    }
    for(let s of [-131,-657]){
      let a=s-47,b=s+47;
      stroke(g,shell(a,53,117),shell(b,53,117),dark,9);
      stroke(g,shell(a,56,119),shell(b,56,119),'#d0c38f',2);
    }
    f.signature(wetBrush);
  }
  function apron(end,dir){
    let v=(u,h,z)=>shell(end+dir*u,h,z);
    let shape=[];
    for(let j=0;j<=20;j++){let q=j/10-1;shape.push(v(-18*abs(q)**8,86,120*q))}
    for(let j=20;j>=0;j--){let q=j/10-1;shape.push(v(5-22*abs(q)**8,24+17*q*q,117*q))}
    poly(g,shape,'#1c3544');
    for(let j=0;j<3;j++){
      let pts=[];
      for(let i=0;i<=16;i++){let q=i/8-1;pts.push(v(8-26*abs(q)**6,35+9*j+5*q*q,122*q))}
      path(g,pts,['#556775','#233f50','#b1ac91'][j],j===2?2.7:5)
    }
    let a=v(17,50,0);stroke(g,v(2,50,0),a,'#172c41',16);
    stroke(g,v(17,50,-17),v(17,50,17),'#16263b',15);
    stroke(g,v(17,56,-15),v(17,56,14),'#66727a',3)
  }
  function roof(){
    const cap=(s,u,v)=>shell(s,324+v,u);
    const rail=[[-126,0,'#305e60'],[-126,7,'#54b9a3'],[-116,16,'#8cdebd'],[-84,26,'#8eedc5'],[-46,30,'#79d3b4'],[32,31,'#6ecfb1'],[79,27,'#5bbd9e'],[107,21,'#3eaf96'],[120,14,'#278d83'],[125,7,'#176976'],[125,0,'#173d50']];
    let a=-N+9,b=-9;
    for(let side of [a,b]){
      let shape=rail.map(([u,v])=>cap(side,u,v));
      poly(g,shape,P.verdigris,dark,1)
    }
    for(let i=0;i<rail.length-1;i++){
      let [u0,v0,c]=rail[i],[u1,v1]=rail[i+1];
      quad(g,cap(a,u0,v0),cap(b,u0,v0),cap(b,u1,v1),cap(a,u1,v1),c);
    }
    for(let q of [a,b]){
      let x=front+q*co+si*328;
      if(q===a?E>x:E<x)continue;
      poly(g,rail.map(([u,v])=>cap(q,u,v)),P.verdigris,dark,1.41);
    }
    stroke(g,cap(a,125,0),cap(b,125,0),'#1d444c',4);
    stroke(g,cap(a,124,7),cap(b,124,7),'#86d4bc',2);
    for(let x=-751;x<-15;x+=84){
      path(g,rail.slice(3,10).map(([u,v])=>cap(x,u,v+1.5)),'#278880',2.45)
    }
    for(let [x,w] of [[-692,95],[-287,76],[-164,61]]){
      let A=cap(x,-39,30),G=cap(x+w,-39,30),C0=cap(x+w,39,30),D0=cap(x,39,30);
      let l=cap(x,-39,46),m=cap(x+w,-39,46),n=cap(x+w,39,46),r=cap(x,39,46);
      quad(g,A,G,C0,D0,dark);
      quad(g,A,l,r,D0,'#456b6f');quad(g,G,m,n,C0,'#507773');
      quad(g,D0,r,n,C0,'#265257');quad(g,l,m,n,r,'#aacbab');
      for(let j=0;j<6;j++)stroke(g,cap(x+8+j*(w-14)/6,40,43),cap(x+8+j*(w-14)/6,40,33),'#759988',1.65)
    }
    let [x,y]=cap(-3,0,16),L=scale(front,0);
    if(E>front-70){
      oval(g,x,y,12*L,16.5*L,'#224a56');
      oval(g,x+L*2,y,9*L,12*L,'#f9c766');
      oval(g,x+L*3,y,6*L,8*L,'#fff9d6');
      stain(g,x,y,47*L,38*L,0,'#ffda6e',.42)
    }
  }
  function pickup(){
    // Two equal-length links on either side of a diamond. The carbon shoe
    // follows the catenary even when the suspension moves independently.
    const foot=-469,x=front+foot*co+si*361,H0=(369+bounce)/co,h=wireHeight(x)-H0;
    const u=sqrt(max(0,103**2-(h/2)**2));
    for(let z of [-31,31]){
      for(let s of [foot-72,foot+72]){
        stroke(g,shell(s,351,z),shell(s,373,z),dark,8);
        for(let j=0;j<3;j++)stroke(g,shell(s-5,356+5*j,z),shell(s+5,356+5*j,z),'#bfc69c',2.7)
      }
      stroke(g,p(x-87,H0,z),p(x+96,H0,z),'#243d49',7);
      stroke(g,p(x-86,H0+2,z),p(x+96,H0+2,z),'#c29d6b',1.6);
      for(let sign of [-1,1]){
        let a=p(x,H0,z),b=p(x+sign*u,H0+h*.5,z),c=p(x,H0+h,z);
        path(g,[a,b,c],'#233748',5.2);
        path(g,[a,b,c],'#8d6f56',1.65);
        oval(g,...b,4.5,4.4,'#293945');
        stroke(g,b,p(x+sign*u,H0+h*.5,-z),'#2a3b45',3)
      }
    }
    let y=wireHeight(x);
    path(g,[p(x,y-11,-74),p(x,y,-55),p(x,y,55),p(x,y-11,74)],'#243745',5);
    stroke(g,p(x,y,-52),p(x,y,52),'#b48056',2.3)
  }
  function tram(){
    bogies();
    let side=(u,v)=>shell(-N+18+wallW*u,324-v*wallH,120);
    poly(g,[side(0,0),side(1,0),side(1,1),side(0,1)],P.shadow);
    for(let i=0;i<2;i++){
      let end=i?-N:0,dir=i?-1:1;
      let cap=(u,v)=>shell(end-18*dir*(abs(2*u-1)**8),324-v*wallH,120-u*240);
      let show=i?front-N*co>E-360:front<E+335;
      // The near corner wraps past the end of the side panel.
      let x0=end-dir*18;
      quad(g,shell(x0,322,120),shell(end,322,105),shell(end,72,105),shell(x0,72,120),P.shadow);
      apron(end,dir);
      if(show){
        poly(g,[cap(0,0),cap(1,0),cap(1,1),cap(0,1)],P.shadow);
        plate(g,dynamicPlate(i+1),cap,17,5);
        if(i?front-N*co>E:front<E){
          for(let u of [.1875,.8125]){
            let [x,y]=cap(u,190/259);
            let s=scale(front+end*co,120-240*u),c=i?'#ff5645':'#ffe27a';
            stain(g,x,y,47*s,39*s,0,c,.5);
            if(!i)star(g,x,y,s*(11+3*cos(t*4)),'#fffad4',.77,-.2)
          }
        }
      }
    }
    plate(g,dynamicPlate(0),side,36,5);
    roof();pickup();
    highlights()
  }

  function highlights(){
    // Sun catches a different length of the sill as the carriage changes bearing.
    for(let x of [-684,-622,-505,-421,-336,-255,-173,-51]){
      let a=x+front+E*.18+184,u=exp(-a*a/5200);
      if(u<.025)continue;
      let [q,v]=shell(x,172,122);
      let [l,h]=shell(x-47,172,122),[r,k]=shell(x+47,172,122);
      stroke(g,[l,h],[r,k],ink('#fffacc',u),3.9);
      star(g,q,v,20*u,'#fff8c4',u,-.13);
      stain(g,q,v,81,41,.2,'#ffb843',.21*u)
    }
  }


  function shower(){
    if(t>1.1)return;
    let r=rand(7182);
    for(let i=0;i<174;i++){
      let x=r()*1320,y=r()*1300,l=(.35+r()*.85),speed=(750+r()*850)*l,end=.18+r()*.9;
      let k=1-ease(end-.24,end,t);
      if(k<.02)continue;
      y=((y+t*speed)%1340)-56;x-=.16*y;
      blade(g,x,y,-4*l,28*l,2.47*l,ink('#e1fff4',k*.73));
    }
  }
  function fibre(){
    const w=g.canvas.width,h=g.canvas.height,n=w*h,res=w/1200;
    let [lightness,flow]=f.memo('rag paper'+w,()=>{
      let r=rand(487),grain=field(30324),rough=field(8159),a=new Int16Array(n),b=new Int32Array(n);
      for(let y=0;y<h;y++)for(let x=0;x<w;x++){
        let u=x/res,v=y/res,i=x+y*w;
        let l=grain(u*.119+v*.039,v*.281),q=rough(u*.068,v*.047),
          m=rough(u*.39,v*.56),k=(r()+r()-1);
        let d=16*k+17*l+10*q+13*m;
        a[i]=d>24?d*2.5:d;
        let sx=Math.round((q*.91+l*1.99+.73*m)*res),sy=Math.round((m*1.67+grain(v*.09,u*.15)*1.4)*res);
        b[i]=(clamp(x+sx,0,w-1)+clamp(y+sy,0,h-1)*w)*4
      }
      return [a,b]
    });
    let data=g.getImageData(0,0,w,h),px=data.data,src=new Uint8ClampedArray(px);
    for(let i=0,j=0;i<n;i++,j+=4){
      let k=flow[i],a=lightness[i];
      px[j]=src[j]*.55+src[k]*.45+a;
      px[j+1]=src[j+1]*.55+src[k+1]*.45+a*.96;
      px[j+2]=src[j+2]*.55+src[k+2]*.45+a*.89
    }
    g.putImageData(data,0,0)
  }
  g.fillStyle='#c0ddcc';g.fillRect(0,0,1200,1200);
  sky();hills();road();plants(false);curb();catenary();lastDrops();tram();plants(true);
  const sx=600+F*tan(theta+(1796-2200)/1650);
  stain(g,sx,96,524,635,-.19,'#ffedac',.16*light);
  if(light<1)rect(g,0,0,1200,1200,ink('#254f7d',.26*(1-light)));
  shower();fibre()
}
