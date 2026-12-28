// Small geometric operations, no named art styles or subject bank.
// Lengths are in drawing units. Input coordinates live in the current material's local frame.
const C=(()=>{
  const TAU=Math.PI*2,clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,t)=>a+(b-a)*t;
  function ease(a,b,t){const x=clamp((t-a)/(b-a));return x*x*(3-2*x)}
  function rand(seed=1){
    let s=2166136261;for(let ch of String(seed))s=Math.imul(s^ch.charCodeAt(0),16777619);
    return ()=>{s=(s+0x6D2B79F5)|0;let q=Math.imul(s^(s>>>15),1|s);q^=q+Math.imul(q^(q>>>7),61|q);return ((q^q>>>14)>>>0)/4294967296}
  }
  function rgb(hex){
    if(typeof hex!=='string'||!/^#[0-9a-fA-F]{6}$/.test(hex))throw Error('Use six-digit hex colors, got '+hex);
    const n=parseInt(hex.slice(1),16);return [n>>>16,n>>>8&255,n&255]
  }
  function tint(a,b,t){const p=rgb(a),q=rgb(b);return '#'+p.map((v,k)=>Math.round(mix(v,q[k],clamp(t))).toString(16).padStart(2,'0')).join('')}
  function alpha(hex,a){return 'rgba('+rgb(hex).join(',')+','+clamp(a)+')'}
  function paint(g,p,fill,stroke,width=1){
    if(typeof p==='string')p=new Path2D(p);
    if(fill){g.fillStyle=fill;g.fill(p)}
    if(stroke&&width>0){g.strokeStyle=stroke;g.lineWidth=width;g.stroke(p)}
    return p
  }
  function poly(g,pts,fill,stroke,width=1,close=true){
    const p=new Path2D();pts.forEach(([x,y],i)=>i?p.lineTo(x,y):p.moveTo(x,y));if(close)p.closePath();
    return paint(g,p,fill,stroke,width)
  }
  function line(g,x,y,X,Y,c,w=1){if(w<=0)return;g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.lineWidth=w;g.strokeStyle=c;g.stroke()}
  function oval(g,x,y,rx,ry,c,angle=0,stroke=null,width=1){
    if(rx<=0||ry<=0)return;const p=new Path2D();p.ellipse(x,y,rx,ry,angle,0,TAU);return paint(g,p,c,stroke,width)
  }
  function gradient(g,x0,y0,x1,y1,...colors){
    const fill=g.createLinearGradient(x0,y0,x1,y1);
    colors.forEach((v,i)=>Array.isArray(v)?fill.addColorStop(v[0],v[1]):fill.addColorStop(i/(colors.length-1),v));return fill
  }
  function local(g,x,y,angle,sx,sy,fn){
    g.save();try{g.translate(x,y);g.rotate(angle);g.scale(sx,sy);fn(g)}finally{g.restore()}
  }
  function clip(g,p,fn){g.save();try{g.clip(typeof p==='string'?new Path2D(p):p);fn(g)}finally{g.restore()}}
  function surface(w,h,fn){const c=document.createElement('canvas');c.width=Math.ceil(w);c.height=Math.ceil(h);
    const g=c.getContext('2d');g.lineCap=g.lineJoin='round';fn(g,c);return c}
  // A stroke described by a parametric centreline and a changing FULL width.
  function ribbon(g,point,width,color,n=22){
    const a=[],b=[];
    for(let i=0;i<=n;i++){
      const t=i/n,[x,y]=point(t),[l,m]=point(clamp(t-.001)),[r,s]=point(clamp(t+.001));
      const D=Math.hypot(s-m,r-l)||1,w=(typeof width==='function'?width(t):width)*.5;
      const dx=w*(s-m)/D,dy=w*(l-r)/D;a.push([x+dx,y+dy]);b.push([x-dx,y-dy])
    }
    return poly(g,a.concat(b.reverse()),color)
  }
  // Texture anchors are sampled BEFORE clipping, so the same seed moves with the shape.
  function scatter(g,mask,[x,y,w,h],seed,n,mark){
    const rnd=rand(seed);
    clip(g,mask,()=>{for(let i=0;i<n;i++)mark(g,x+rnd()*w,y+rnd()*h,rnd,i)})
  }
  function hatch(g,mask,[x,y,w,h],color,step,width,angle=0,offset=0){
    if(!Number.isFinite(step)||step<=0||!(width>0))throw Error('Use positive finite hatch dimensions');
    const d=Math.hypot(w,h)*.52;
    if(!Number.isFinite(d)||2*d/step>1e4)throw Error('Too many hatch strokes');
    clip(g,mask,()=>local(g,x+w/2,y+h/2,angle,1,1,()=>{
      g.beginPath();for(let i=-d+offset%step;i<=d;i+=step){g.moveTo(-d,i);g.lineTo(d,i)}
      g.strokeStyle=color;g.lineWidth=width;g.stroke()
    }))
  }
  function broken(g,mask,color,width,dash,gap,offset=0){
    g.save();g.setLineDash([dash,gap]);g.lineDashOffset=offset;paint(g,mask,null,color,width);g.restore()
  }
  // Bounded radial wash scaled along a local axis. Avoid a scene-wide blur.
  function stain(g,x,y,rx,ry,angle,color,strength=1){
    if(!(rx>0&&ry>0))return;
    local(g,x,y,angle,rx,ry,()=>{
      const z=g.createRadialGradient(0,0,0,0,0,1);
      z.addColorStop(0,alpha(color,strength));z.addColorStop(.6,alpha(color,.55*strength));z.addColorStop(1,alpha(color,0));
      g.fillStyle=z;g.fillRect(-1,-1,2,2)
    })
  }
  function curve(c,x){
    const k=clamp(x)*4,idx=Math.min(3,Math.floor(k));
    return mix(c.range[0],c.range[1],mix(c.percent[idx],c.percent[idx+1],k-idx)/100)
  }
  return Object.freeze({TAU,clamp,mix,ease,rand,rgb,tint,alpha,paint,poly,line,oval,gradient,local,clip,surface,
                        ribbon,scatter,hatch,broken,stain,curve,...geometry({clamp,mix})})
})();
