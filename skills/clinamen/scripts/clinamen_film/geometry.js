// Pure helpers for material coordinates and constrained motion. No subject or color presets.
function geometry({clamp,mix}) {
  function joint(a,b,l1,l2,side=1){
    if(!(l1>0 && l2>0))throw Error("Joint lengths must be positive");
    const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy);
    const x=d?dx/d:1,y=d?dy/d:0;
    const reach=clamp(d,Math.abs(l1-l2),l1+l2);
    const projected=reach?(reach*reach+l1*l1-l2*l2)/(2*reach):0;
    const height=Math.sqrt(Math.max(0,l1*l1-projected*projected))*(side<0?-1:1);
    return {corner:[a[0]+x*projected-y*height,a[1]+y*projected+x*height],
            end:[a[0]+x*reach,a[1]+y*reach],reachable:Math.abs(d-reach)<1e-6};
  }
  function track(points){
    if(points.length<2)throw Error("A guide needs at least two points");
    const valid=[points[0]],s=[0];
    for(let i=1;i<points.length;i++){
      const last=valid.at(-1),p=points[i],len=Math.hypot(p[0]-last[0],p[1]-last[1]);
      if(len>1.e-7){valid.push(p);s.push(s.at(-1)+len)}
    }
    const length=s.at(-1);
    if(!length)throw Error("Guide has zero length");
    return {length,at(u,offset=0){
      const d=clamp(u)*length;
      let a=0,b=s.length-1;
      while(b-a>1){const mid=(a+b)>>1;if(s[mid]>d)b=mid;else a=mid}
      const p=valid[a],q=valid[b],dl=s[b]-s[a],t=(d-s[a])/dl;
      const dx=(q[0]-p[0])/dl,dy=(q[1]-p[1])/dl;
      return {x:mix(p[0],q[0],t)-dy*offset,y:mix(p[1],q[1],t)+dx*offset,
              angle:Math.atan2(dy,dx),tangent:[dx,dy],normal:[-dy,dx]};
    }};
  }
  function mesh(g,img,uv,xy,faces,{side=0,bleed=.32}={}){
    // Source texture coordinates and destination positions are both in pixels.
    // Caller supplies painter order. Skip degenerate triangles, and optionally cull back faces.
    if(uv.length!==xy.length||!faces.every(f=>f.length===3))throw Error("Invalid mesh");
    let visible=0;
    for(const [i,j,k] of faces){
      const [[u,v],[u1,v1],[u2,v2]]=[uv[i],uv[j],uv[k]];
      const [[x,y],[x1,y1],[x2,y2]]=[xy[i],xy[j],xy[k]];
      const d=(u1-u)*(v2-v)-(u2-u)*(v1-v),q=(x1-x)*(y2-y)-(x2-x)*(y1-y);
      if(Math.abs(d)<1e-7||Math.abs(q)<1e-7||side*d*q<0)continue;
      const a=((x1-x)*(v2-v)-(x2-x)*(v1-v))/d;
      const b=((y1-y)*(v2-v)-(y2-y)*(v1-v))/d;
      const c=((x2-x)*(u1-u)-(x1-x)*(u2-u))/d;
      const h=((y2-y)*(u1-u)-(y1-y)*(u2-u))/d;
      const m=(x+x1+x2)/3,n=(y+y1+y2)/3;
      const mask=new Path2D();
      for(const id of [i,j,k]){
        let [X,Y]=xy[id],s=bleed/(Math.hypot(X-m,Y-n)||1);
        X+=(X-m)*s;Y+=(Y-n)*s;
        if(id===i)mask.moveTo(X,Y);else mask.lineTo(X,Y)
      }
      mask.closePath();g.save();
      try{
        g.clip(mask);g.transform(a,b,c,h,x-a*u-c*v,y-b*u-h*v);
        g.drawImage(img,0,0);visible++;
      }finally{g.restore()}
    }
    return visible;
  }
  // A spatial strip between two rails. Each cell shares both vertices with its neighbour.
  function panels(lo,hi,origin=null){
    if(lo.length!==hi.length||lo.length<2)throw Error("Two equal rails are required");
    const n=lo.length-1,xy=[],cells=[],faces=[];
    for(let j=0;j<=n;j++) {
      xy.push(lo[j],hi[j]);
      if(!j)continue;
      const i=2*(j-1);
      const p=[lo[j-1],hi[j-1],hi[j],lo[j]];
      const m=new Path2D();m.moveTo(...p[0]);for(let k=1;k<4;k++)m.lineTo(...p[k]);m.closePath();
      const tris=[[i,i+1,i+3],[i,i+3,i+2]];
      faces.push(...tris);cells.push({i:j-1,path:m,points:p,faces:tris})
    }
    const shape=new Path2D();
    for(const p of [...hi,...lo.slice().reverse()])shape.lineTo(...p);
    shape.closePath();
    return {n,lo,hi,xy,cells,faces,shape,origin}
  }
  function hinges(x,y,r0,r1,span,n,axis=-Math.PI/2){
    if(!Number.isInteger(n)||n<1||n>1024||r0<0||r1<=r0||!Number.isFinite(span)||Math.abs(span)>2*Math.PI+.0001)
        throw Error("Use 1 to 1024 faces, 0 <= r0 < r1 and span in radians");
    const rail=r=>Array.from({length:n+1},(_,i)=>{
      const a=axis+(i/n-.5)*span;
      return [x+r*Math.cos(a),y+r*Math.sin(a)]
    });
    return panels(rail(r0),rail(r1),[x,y])
  }
  function transfer(g,img,rest,pose,options={}){
    if(rest.n!==pose.n)throw Error("Rest and pose require the same cell count");
    g.save();
    try{
      g.clip(pose.shape);
      return mesh(g,img,rest.xy,pose.xy,pose.faces,options)
    }finally{g.restore()}
  }
  // One pivot, a translating strip, umbrella ribs, rotating slats and curved banners all share panels.
  return {joint,track,mesh,panels,hinges,transfer}
}
