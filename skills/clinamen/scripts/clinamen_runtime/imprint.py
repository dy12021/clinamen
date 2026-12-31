"""No noun dictionaries. Two stateless calls, the second gets the sensory phrase alone."""
from .paths import model_dir
from .c2v_paths import CHECKS
base=model_dir('judge')
from .c2v_fields import record,norm,split
import re
from . import isolate
tuned=model_dir('impression02')
def mount(engine):
    from . import c2v_model
    c2v_model.PROFILES[isolate.VERSION]=isolate
    meta=c2v_model.check_adapter(base,tuned,'chat')
    if meta['identity']['initial_lora']!=engine.info['art']['sha256']:raise ValueError('Wrong parent model')
    engine.net.load_adapter(str(tuned),adapter_name='impression',is_trainable=False,local_files_only=True)
    engine.info['impression']=meta
    return meta
def parse(text,cue):
    fields=[]
    for line,tag in zip(re.split('[｜|]',text.strip()),('触感','节奏','光色')):
        m=re.fullmatch(tag+r'\s*[=:：＝]\s*([^|｜=\n]{2,45})',line.strip())
        if m:fields.append(m[1].strip(' ，；。'))
    if len(fields)!=3 or len(set(fields))!=3 or len(re.split('[｜|]',text.strip()))!=3:return '', 'impression-format'
    if norm(cue) in norm(''.join(fields)):return '', 'literal-in-impression'
    return '｜'.join(k+'='+v for k,v in zip(('触感','节奏','光色'),fields)),None
def batch(engine,words,seed,policy,stats,trace,avoid='',axis=0):
    rows=[dict(index=i,cue=c,fields=[],issues=[]) for i,c in enumerate(words)]
    jobs=[dict(task='feel',cue=w,avoid=avoid) for w in words]
    def first_pass(**job):
        p=isolate.make_prompt(**job)
        angle=('','完全放下物体表面的触感和本色，只从它掠过、接触周围介质时留下的扰动、痕迹与消散过程提炼。',
               '换一个角度，只想象它改变方向或速度时，光线的明暗、折转和边界如何演化。忽略原物的本色和表面。')[axis]
        return p.replace('只答一行：',angle+'只答一行：')
    impressions=engine.complete(jobs,'impression',seed+273,policy,stats=stats,trace=trace,prompt=first_pass)
    render=[];idx=[]
    for row,s in zip(rows,impressions,strict=True):
        row['sense_raw']=s
        middle,why=parse(s,row['cue'])
        if why:row['issues'].append(why);continue
        row['impression']=middle
        call=dict(task='design',impression=middle,avoid=avoid)
        idx.append(row['index']);render.append(call)
    if render:
        # No prefix, hidden state, example, source ID or cue is shared with the second request.
        raw=engine.complete(render,'impression',seed+541,policy,stats=stats,trace=trace,prompt=isolate.make_prompt)
        for i,req,s in zip(idx,render,raw,strict=True):
            r=record(s,dict(task='design',cue=words[i],avoid=avoid))
            rows[i].update(r)
    return rows
def projection(engine,rows,previous):
    from . import c2v_transfer
    head=c2v_transfer.read_projection(CHECKS,base,previous)
    if not head:raise ValueError('Check the transfer projection version')
    ready=[r for r in rows if not r['issues']]
    if not ready:return
    values=[dict(cue=row['cue'],style='，'.join(row['fields'])) for row in ready]
    f,q=c2v_transfer.features(engine,values)
    for r,p in zip(ready,c2v_transfer.scores(head,f),strict=True):
        r.update(transfer=float(p),transfer_veto=bool(p>=head['threshold']))
