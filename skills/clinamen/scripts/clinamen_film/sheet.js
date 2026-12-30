// A material program. All motif geometry, colors, motion and surface data come from the job.
// No subject paths, style names, vocabulary lookup or executable text from a model.
function draw(g,f){
  const {tint,alpha,paint,oval,stain,line,gradient,clamp,mix,ease,local,clip}=C;
  const {w:W,h:H,u,P,q}=f,p=q.sheet;
  const size=Math.min(H,W),k=size/540;
  const e=ease(.055,.91,u),openness=mix(p.start,p.end,e);
  const r=p.geometry==='radial',wave=p.geometry==='wave';
  const n=wave?Math.max(54,4*p.count):p.count;
  const dark=tint(P.edge,'#000000',.43),shine=tint(P.light,'#FFFFFF',.36);
  const cx=W*.5,cy=H*.85;
  const spread=2.68;
  const outer=Math.min(H*.745,W*.43),inner=outer*.389;
  const span=Math.min(W*.784,H*1.4),height=Math.min(H*.558,W*.574);
  const x0=cx-span/2,y0=(H-height)/2;
  // Continuous rails, clamped at the leading edge. Width contraction follows the changing slope.
  function cloth(side,s,z) {
    const lag=8.55*s-3.13*f.t-.6*Math.sin(f.t*1.95)+side*(.08+.12*s);
    const weight=(.35+.65*z)*Math.pow(s, .82);
    const pressure=.94*Math.sin(lag)+.195*Math.sin(lag*1.86+.72*f.t)+.057*Math.sin(lag*3.93-side*.17);
    const y=H*.46+side*height*(.461+.021*Math.sin(lag+.32)*weight)+
             H*(.111*s*s*(1-.69*z)+.221*weight*pressure);
    const x=x0+span*(s-.093*s*s*weight-.034*weight*Math.sin(lag+.9))+
            side*height*.084*weight*Math.sin(lag+.8);
    return [x,y]
  }
  function material(z,flat){
    if(r)return C.hinges(cx,cy,inner,outer,spread*(flat?1:mix(.043,1,z)),n);
    const rail=side=>Array.from({length:n+1},(_,i)=>{
      const s=i/n;
      if(wave&&!flat)return cloth(side,s,z);
      const open=wave?1:mix(.088,1,z),x=cx+(s-.5)*span*open;
      const offset=(i%2===0?-1:1)*height*.037*(1.34-z*.96)*side;
      return [x,H*.5+side*height*.5+(flat?0:offset)]
    });
    return C.panels(rail(-1),rail(1))
  }
  const rest=material(1,true),pose=material(openness,false);
  // Dimensionless curvature of the projected centreline under the first mark.
  function bend(){
    const j=clamp(Math.round((p.marks[0].x??.5)*n),1,n-1);
    const centre=i=>pose.lo[i].map((x,k)=>.5*(x+pose.hi[i][k]));
    const [x,y]=centre(j),[u,v]=centre(j-1),[a,b]=centre(j+1);
    const dx=(a-u)/2,dy=(b-v)/2,ddx=a+u-2*x,ddy=b+v-2*y;
    const curvature=Math.abs(dx*ddy-dy*ddx)/Math.max(1e-9,Math.hypot(dx,dy)**3);
    return clamp(curvature*span/6.9)
  }
  const value=f.bind(wave?bend():openness);
  if(f.plain){
    g.fillStyle=P.ground;g.fillRect(0,0,W,H);
    g.fillStyle=P.front;g.fill(pose.shape);
    g.strokeStyle=P.edge;g.lineWidth=2*k;g.stroke(pose.shape);
    return;
  }
  const depth=p.effect==='depth'?value*k:5.7*k;
  const width=p.effect==='width'?value*k:1.9*k;
  const valueLight=p.effect==='light'?value:(wave?.95:openness);
  const length=p.effect==='length'?value:1;
  const paper=(ctx,w,h,density)=>{
    const rng=C.rand('cut-surface-'+density);
    for(let i=0;i<density;i++){
      const x=rng()*w,y=rng()*h,l=k*(.29+5*rng()**3);
      line(ctx,x,y,x+l,y+(rng()-.5)*l*.54,alpha(i%2?dark:shine,.045+rng()*.12),k*(.26+rng()*.82));
    }
  };
  const bg=f.memo('background-'+f.shot,()=>C.surface(W,H,b=>{
    b.fillStyle=gradient(b,0,0,W*.4,H,P.ground,tint(P.ground,P.light,.21),tint(P.ground,P.edge,.21));
    b.fillRect(0,0,W,H);
    stain(b,.23*W,.19*H,W*.66,H*.8,-.36,shine,.62);
    stain(b,W*.89,H*.94,W*.36,H*.39,-.3,P.reverse,.12);
    paper(b,W,H,11500)
  }));
  g.drawImage(bg,0,0);
  g.save();
  for(let j=5;j>=1;j--){
    g.save();g.translate(k*4.1*j,k*6.7*j);
    g.filter='blur('+(1+j*1.28)+'px)';
    paint(g,pose.shape,alpha(dark,.068));g.restore()
  }
  g.restore();
  // Structural ribs share the same moving vertices as the material.
  function beam(a,b,breadth){
    const l=Math.hypot(b[1]-a[1],b[0]-a[0]);
    const width=breadth*k;
    local(g,a[0],a[1],Math.atan2(b[1]-a[1],b[0]-a[0]),1,1,()=>{
      const path=new Path2D();path.roundRect(-6*k,-width*.5,l+7*k,width,width*.38);
      paint(g,path,gradient(g,0,-width/2,0,width/2,dark,P.edge,tint(P.edge,P.light,.41),P.edge,dark),dark,k*.52);
      line(g,k*9,0,l*.92,0,alpha(shine,.44),k*.65)
    })
  }
  if(p.support) {
    for(let i=0;i<=(wave?0:n);i++){
      let a=r?[cx,cy]:pose.lo[i],b=pose.hi[i];
      beam(a,b,r?5.2:3.25)
    }
  }
  const pos=r?[cx,cy-.5*(outer+inner)]:[cx,H*.5];
  const base=r?outer-inner:height;
  const print=f.memo('ink-'+f.shot+':'+f.omitMarks,()=>C.surface(W,H,ctx=>{
    ctx.fillStyle=gradient(ctx,0,0,0,H,tint(P.front,P.light,.43),P.front,tint(P.front,P.reverse,.17));
    ctx.fillRect(0,0,W,H);
    if(!f.omitMarks)for(const m of p.marks)for(let repeat=0;repeat<(m.copies||1);repeat++){
      const x=pos[0]+(m.x-.5)*(r?base:span),y=pos[1]+(m.y-.5)*base;
      const copies=m.copies||1;
      ctx.save();
      if(copies>1){
        const left=pos[0]-(r?base:span)*.5;
        ctx.translate(left+(r?base:span)*repeat/copies,0);
        ctx.scale(1/copies,1);ctx.translate(-left,0)
      }
      const pigment=P[m.color];
      if(m.kind==='line'){
        line(ctx,x,y,x+m.w*base,y+m.h*base,pigment,2.6*k);ctx.restore();continue
      }
      let path=new Path2D();
      if(m.kind==='ellipse')path.ellipse(x,y,m.w*base/2,m.h*base/2,0,0,Math.PI*2);
      else if(m.kind==='rect')path.rect(x-m.w*base/2,y-m.h*base/2,m.w*base,m.h*base);
      else {
        const sx=(r?base:span)/1000,sy=base/1000;
        path.addPath(new Path2D(m.d),new DOMMatrix([sx,0,0,sy,pos[0]-sx*500,pos[1]-sy*500]))
      }
      local(ctx,.85*k,3.8*k,0,1,1,()=>paint(ctx,path,alpha(dark,.24),alpha(dark,.11),2*k));
      paint(ctx,path,gradient(ctx,0,pos[1]-base*.36,0,pos[1]+base*.36,tint(pigment,P.light,.16),
                            pigment,tint(pigment,dark,.27)),tint(pigment,dark,.35),k*1.4);
      local(ctx,0,-.85*k,0,1,1,()=>paint(ctx,path,null,alpha(shine,.77),k*1.15));
      ctx.restore()
    }
    if(wave){
      for(let i=0;i<height;i+=1.9*k)line(ctx,x0,y0+i,x0+span,y0+i,alpha(i%2>.9?shine:dark,.10),.46*k);
      for(let j=0;j<span;j+=2.4*k)line(ctx,x0+j,y0,x0+j,y0+height,alpha(shine,.16),.65*k)
    }
    paper(ctx,W,H,21000)
  }));
  local(g,0,4*k,0,1,1,()=>paint(g,pose.shape,tint(P.edge,P.reverse,.47),dark,.9*k));
  paint(g,pose.shape,P.front);
  C.transfer(g,print,rest,pose);
  for(const cell of pose.cells) {
    const [a,b,c,d]=cell.points;
    const x1=mix(a[0],b[0],.72),y1=mix(a[1],b[1],.72);
    const x2=mix(d[0],c[0],.72),y2=mix(d[1],c[1],.72);
    if(wave) {
      const colorAt=i=>{
        const a=pose.lo[Math.max(0,i-1)],b=pose.lo[Math.min(n,i+1)];
        const tilt=Math.atan2(b[1]-a[1],b[0]-a[0]);
        const gain=Math.cos(tilt-.7);
        const bright=gain+.115*Math.sin(13*i/n-3.1*f.t);
        return alpha(bright>.81?shine:dark,clamp(Math.abs(bright-.81)*.77,0,.63))
      };
      const c1=colorAt(cell.i),c2=colorAt(cell.i+1);
      paint(g,cell.path,gradient(g,x1,y1,x2,y2,c1,c2),c2,.43*k);
      continue
    }
    const shade=cell.i%2===0;
    const roll=wave?.6+.3*Math.sin(cell.i*.4-f.t*2.6):1-openness*.58;
    const col=gradient(g,x1,y1,x2,y2,
      alpha(shade?dark:shine,roll*(shade?.53:.59)),alpha(shade?P.reverse:P.light,.09+roll*.108),
      alpha(shade?P.reverse:dark,roll*(shade?.17:.22)));
    paint(g,cell.path,col,alpha(dark,.18),.72*k)
  }
  f.target(pose.shape);
  f.signature(()=>clip(g,pose.shape,()=>{
    // Explicitly attach the dynamic outline to the same material coordinates as the marks.
    const strokes=C.surface(W,H,b=>{
      if(!f.omitMarks)for(const m of p.marks)for(let j=0;j<(m.copies||1);j++) {
        const copies=m.copies||1;
        const sx=(r?base:span),x=pos[0]+(m.x-.5)*sx,y=pos[1]+(m.y-.5)*base;
        const left=pos[0]-sx*.5;
        b.save();b.translate(left+sx*j/copies,0);b.scale(1/copies,1);b.translate(-left,0);
        const path=new Path2D();
        let lengthPx=0;
        if(m.kind==='path'){
          const el=document.createElementNS('http://www.w3.org/2000/svg','path');
          el.setAttribute('d',m.d);
          lengthPx=el.getTotalLength();
          b.translate(left,pos[1]-base/2);b.scale(sx/1000,base/1000);
          path.addPath(new Path2D(m.d));
        }else if(m.kind==='ellipse'){
          const a=m.w*base/2,d=m.h*base/2;
          path.ellipse(x,y,a,d,0,0,2*Math.PI);
          lengthPx=Math.PI*(3*(a+d)-Math.sqrt((3*a+d)*(a+3*d)))
        }else if(m.kind==='line'){
          path.moveTo(x,y);path.lineTo(x+base*m.w,y+base*m.h);lengthPx=base*Math.hypot(m.w,m.h)
        }else{
          path.rect(x-base*m.w/2,y-base*m.h/2,base*m.w,base*m.h);lengthPx=2*base*(m.w+m.h)
        }
        if(length<1)b.setLineDash([Math.max(.01,lengthPx*length),lengthPx*2]);
        const px=(m.kind==='path'?1000/base:1);
        const edge=tint(dark,shine,valueLight);
        b.translate(0,depth*.24*px);
        paint(b,path,null,alpha(dark,.81),width*2.1*px);
        b.translate(0,-depth*.24*px);
        paint(b,path,null,edge,width*1.66*px);
        b.restore()
      }
    });
    C.transfer(g,strokes,rest,pose);
    const bright=tint(tint(P.reverse,dark,.55),shine,valueLight);
    for(const cell of pose.cells) {
      const [a,b,c,d]=cell.points;
      const f0=cell.i%2===0;
      if(wave){
        const stitch=alpha(dark,.74);
        for(let f of [.027,.973]){
          const x=mix(a[0],b[0],f),y=mix(a[1],b[1],f);
          const end=[mix(d[0],c[0],f),mix(d[1],c[1],f)];
          line(g,x,y,...end,stitch,1.6*k);
          if(cell.i%2===0)line(g,x,y+2*k,end[0],end[1]+2*k,shine,k)
        }
        if(cell.i===0||cell.i===n-1)line(g,...a,...b,alpha(dark,.63),4.6*k);
        if(cell.i%Math.max(3,Math.round(n/6))===0)line(g,...a,...b,alpha(P.edge,.66),k*.84);
        continue
      }
      clip(g,cell.path,()=>{
        const z=mix(.25,1,length);
        const X=mix(b[0],a[0],z),Y=mix(b[1],a[1],z);
        line(g,...b,X,Y,alpha(f0?dark:P.reverse,.24),depth*2);
        line(g,...b,X,Y,alpha(bright,.93),width*2.1);
        line(g,...b,...c,bright,width*3.25);
        line(g,...a,...d,alpha(bright,.9),width*3);
        const parallel=r?.057:.042;
        const edge=[a,b,c,d].map((p0,j)=>[mix(p0[0],cell.points[[1,0,3,2][j]][0],parallel),
                                            mix(p0[1],cell.points[[1,0,3,2][j]][1],parallel)]);
        const [m,h,l,v]=edge;
        for(const [a0,b0] of [[h,l],[m,v]]){
          const n=[mix(a0[0],b0[0],length),mix(a0[1],b0[1],length)];
          line(g,...a0,...n,alpha(dark,.78),1.9*k);
          line(g,a0[0],a0[1]-k,n[0],n[1]-k,alpha(bright,.91),k*.92)
        }
      });
    }
  }));
  paint(g,pose.shape,null,alpha(dark,.66),.94*k);
  if(p.support&&r) {
    for(let i of [0,n])beam([cx,cy],pose.hi[i],10.8);
    for(const [size,c] of [[10,dark],[8,P.edge],[5.6,shine],[3.6,accentColor()],[1.45,shine]])oval(g,cx,cy,size*k,size*k,c);
  }
  function accentColor(){return tint(P.accent,dark,.42)}
}
