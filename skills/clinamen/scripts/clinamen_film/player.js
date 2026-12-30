// The same renderer serves export and the interactive player.
(()=>{
  const S=window.filmSpec,el=id=>document.getElementById(id),canvas=el('screen'),seeker=el('seek');
  const g=canvas.getContext('2d',{alpha:false});
  const starts=[0];
  for(let r of S.shots)starts.push(starts.at(-1)+r.frames);
  const fixed=!!window.__batch;
  const cache=new Map();
  function memo(key,make){if(!cache.has(key))cache.set(key,make());return cache.get(key)}
  let current=0,running=false,mode='normal',origin=0;
  function render(frame,opt={}){
    if(!Number.isInteger(frame)||frame<0||frame>=S.frames)throw Error('Frame out of range');
    const shot=starts.findIndex(t=>t>frame)-1,q=S.shots[shot],local=frame-starts[shot],t=frame/S.fps;
    const c=q.control,info={frame,shot,local,input:null,value:null,used:0,signatureCalls:0};
    const targets=new Path2D();
    const f=Object.freeze({frame,shot,local,t,seconds:local/S.fps,u:local/(q.frames-1),progress:frame/(S.frames-1),
      fps:S.fps,w:S.width,h:S.height,P:S.look.palette,q,memo,
      omitMarks:!!opt.omitMarks,plain:!!opt.plain,
      bind(x){
        if(!c)throw Error('This shot has no declared control');
        if(!Number.isFinite(x)||x<-.000001||x>1.000001)throw Error('bind expects a normalized, finite driver, got '+x);
        if(info.used++)throw Error('Measure the driver once per frame, reuse its result for all marks');
        info.input=C.clamp(x);info.value=C.curve(c,opt.force??x);return info.value
      },
      target(shape){
        // Record an independent silhouette in bitmap coordinates, including the preview scale.
        targets.addPath(typeof shape==='string'?new Path2D(shape):shape,g.getTransform());
        info.targets=(info.targets||0)+1;
      },
      signature(drawLayer){
        info.signatureCalls++;
        if(!opt.mute){g.save();try{drawLayer(g)}finally{g.restore()}}
      }
    });
    g.reset();g.scale(canvas.width/S.width,canvas.height/S.height);
    g.lineJoin='round';g.lineCap='round';
    g.save();try{draw(g,f)}finally{g.restore()}
    if(opt.target){
      g.reset();g.fillStyle='#000000';g.fillRect(0,0,canvas.width,canvas.height);
      g.fillStyle='#FFFFFF';g.fill(targets);
    }
    if(c&&!info.used)throw Error('Missing f.bind in shot '+(shot+1)+' frame '+frame);
    return info
  }
  const preview=scale=>{canvas.width=Math.max(1,Math.round(S.width*scale));canvas.height=Math.max(1,Math.round(S.height*scale));cache.clear()};
  function snap(frame,opt={}){
    const info=render(frame,opt);
    return {info,pixels:canvas.toDataURL('image/png').split(',')[1]}
  }
  function jpeg(frame){
    const info=render(frame);
    return {info,pixels:canvas.toDataURL('image/jpeg',.962).split(',')[1]}
  }
  window.clinamen=Object.freeze({render,snap,jpeg,preview,starts:starts.slice()});
  if(fixed){preview(1);return}
  const clock=n=>Math.floor(n/60)+':'+String(n%60).padStart(2,'0');
  function display(frame){
    current=frame;
    const idx=starts.findIndex(t=>t>frame)-1,c=S.shots[idx].control;
    const q=S.shots[idx];
    el('outline').hidden=!q.probe.contained;el('removeMarks').hidden=!q.sheet;
    if((mode==='mask'&&!q.probe.contained)||(mode==='bare'&&!q.sheet))mode=el('view').value='normal';
    el('whole').hidden=!q.whole_direction;
    if(mode==='plain'&&!q.whole_direction)mode=el('view').value='normal';
    const opt={mute:mode==='muted',target:mode==='mask',omitMarks:mode==='bare',plain:mode==='plain'};
    if(c&&(mode==='low'||mode==='high'))opt.force=c.percent.indexOf((mode==='low'?Math.min:Math.max)(...c.percent))/4;
    const info=render(frame,opt);seeker.value=frame;
    el('time').textContent=clock(Math.floor(frame/S.fps))+' / '+clock(Math.ceil(S.frames/S.fps));
    el('cue').textContent=(idx+1)+' / '+S.shots.length+'　'+S.shots[idx].scene;
    el('meter').textContent='第 '+(frame+1)+' / '+S.frames+' 帧'+(!c?'':'　'+c.driver+' '+Math.round(info.input*100)+'%　'+c.parameter+' '+info.value.toFixed(2)+' '+c.unit);
  }
  function play(on){running=on;origin=performance.now()-current*1000/S.fps;el('play').textContent=running?'暂停':'播放'}
  function tick(t){
    if(running){
      let i=Math.max(0,Math.floor((t-origin)*S.fps/1000));
      if(i>=S.frames){i=0;origin=t}
      if(i!==current)display(i)
    }
    requestAnimationFrame(tick)
  }
  el('play').onclick=()=>play(!running);
  el('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():canvas.requestFullscreen();
  el('view').onchange=e=>{play(false);mode=e.target.value;display(current)};
  seeker.max=S.frames-1;seeker.oninput=e=>{play(false);display(+e.target.value)};
  document.addEventListener('keydown',e=>{
    if(e.target.matches('input,button,select'))return;
    if(e.key===' '){e.preventDefault();play(!running)}
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){play(false);display(C.clamp(current+(e.key==='ArrowLeft'?-1:1),0,S.frames-1))}
  });
  preview(1);display(0);play(!matchMedia('(prefers-reduced-motion:reduce)').matches);requestAnimationFrame(tick)
})();
