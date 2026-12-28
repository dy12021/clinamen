"""Plug a caller-owned, explicitly authorized generation function into the local director."""
from pathlib import Path
from tempfile import mkdtemp
from .job import save,safe_file,require,digest,dump
from .bridge import packet,project_key,stage,extract_text,failed_draw

def propose(folder,create,*,provider='neutral',model='',mode='split',limit=12288,
            study=True,feedback='',images=True,geometry=None):
    """Prepare / call / stage only. Never execute a model response or replace an existing film.

    Pass a caller's own Responses or Messages .create method, or for a custom model
    use a callable accepting instructions, text, images as keyword arguments. Calls
    send the selected project material to that callable. Only use an authorized host.
    """
    require(callable(create),'需要调用方传入已获授权的模型调用函数。')
    require(mode in ('split','full','sheet','repair','repaint','redraw'),'未知制作模式。')
    job=Path(folder).resolve()
    key=project_key(job)
    cache=safe_file(job,'rounds');cache.mkdir(exist_ok=True)
    prefix=mode+'-'
    dest=Path(mkdtemp(prefix=prefix,dir=cache))
    trail=[]
    def send(phase,**kwargs):
        require(project_key(job)==key,'工程在制作过程中变更，请比较本轮原稿。')
        request=packet(job,phase=phase,model=model,provider=provider,limit=limit,**kwargs)
        raw=create(**request)
        if hasattr(raw,'model_dump'):
            raw=raw.model_dump(mode='json')
        if isinstance(raw,dict) and ('output' in raw or 'output_text' in raw or 'content' in raw):
            raw=extract_text(raw)
        text=raw if isinstance(raw,str) else dump(raw)
        reply=safe_file(dest,phase+'.txt')
        reply.write_bytes(text.encode('utf8'))
        trail.append(dict(phase=phase,request_sha256=digest(dump(request)),reply_sha256=digest(text)))
        save(safe_file(dest,'manifest.json'),dict(parent=key,provider=provider,model=model,steps=trail))
        require(project_key(job)==key,'工程在等待回复时变更。已保留回复，不覆盖本地编辑。')
        return reply
    options={}
    if mode in ('repair','repaint','redraw'):
        if images and not failed_draw(job):
            verdict=send('critic',feedback=feedback).read_text('utf8')
            feedback=feedback+'\n'+verdict
        options.update(review=True,text_only=not images,feedback=feedback)
        if mode=='redraw':
            response=send('draw',geometry=geometry,**options)
            result=stage(job,response,draw_only=True)
        elif mode=='repaint':
            response=send('sheet',**options)
            result=stage(job,response,sheet=True)
        else:
            result=stage(job,send('full',**options))
    else:
        if study and mode!='full':options['study']=send('motion')
        options['feedback']=feedback
        if mode=='split':
            layout=send('plan',**options)
            response=send('draw',layout=layout,geometry=geometry,**options)
            result=stage(job,response,layout=layout)
        elif mode=='sheet':
            result=stage(job,send('sheet',**options),sheet=True)
        else:
            result=stage(job,send('full',**options))
    return {**result,'round':str(dest),'steps':[a['phase'] for a in trail]}
