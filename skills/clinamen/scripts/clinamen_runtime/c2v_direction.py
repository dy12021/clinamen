"""Optional, separately versioned whole-frame direction for existing animation plans."""
from copy import deepcopy
from pathlib import Path
import hashlib,json,os,re
from . import c2v_frame
from .c2v_fields import grams,norm
from .sampling import SamplingPolicy
from .stylewords import forbidden

def resolve(root,payload,parent,state):
    mode=payload.get('frame_mode','auto')
    from .paths import CATALOG, check_role, model_dir
    if mode=='off':
        return None
    if mode=='auto' and not (model_dir('frame')/'adapter_model.safetensors').is_file():
        state['frame_direction']={'enabled':False,'reason':'not-installed'}
        return None
    folder=check_role('frame')
    entry=CATALOG['frame']
    if entry['parent']!=parent or entry['template']!=c2v_frame.VERSION:
        raise ValueError('Bad frame adapter lineage')
    return folder


def inspect(raw,req,cue):
    try:obj=c2v_frame.parse(raw)
    except ValueError:return None,'format',[]
    text=' '.join(obj.values())
    if any(w in text.casefold() for w in forbidden(req['avoid'])):return None,'avoid',[]
    if cue and norm(cue) and norm(cue) not in norm(req['style']+req['topic']) and norm(cue) in norm(text):
        return None,'literal-cue',[]
    if len(set(obj.values()))<5 or re.search(r'(.{3,12})\1{2,}|无法回答|待补|待定|字数限制',text):
        return None,'degenerate',[]
    notes=[]
    # Lexical checks are advisory. A synonym may have no overlapping bigram.
    if not grams(req['topic']) & (grams(obj['layout'])|grams(obj['motion'])|grams(obj['shape'])):notes.append('check-subject')
    if not grams(req['style']) & (grams(obj['shape'])|grams(obj['motion'])):notes.append('check-style')
    return obj,None,notes

def prioritize(items):
    """Prefer complete plans and show a visually distinct second option. Respect prior order for ties."""
    def quality(it):
        return (sum(bool(s.get('frame_direction')) for s in it['shots']),-sum(len(s.get('frame_review',[])) for s in it['shots']))
    ranked=sorted(items,key=quality,reverse=True)
    if len(ranked)<3:return ranked
    def features(it):
        return set().union(*(grams(s['frame_direction'][k]) for s in it['shots'] if s.get('frame_direction')
                             for k in ('layout','shape','motion')))
    first=features(ranked[0])
    def alternative(it):
        f=features(it)
        return quality(it),len(first^f)/max(1,len(first|f)) if f and first else 0
    second=max(ranked[1:],key=alternative)
    ranked.insert(1,ranked.pop(ranked.index(second)))
    return ranked

def direct(engine,payload,result,identifier):
    state=result['status'];trace=result['_trace']
    items=deepcopy(result['directions'])
    jobs=[(it,j,s) for it in items for j,s in enumerate(it['shots'])]
    from .c2v_staging import frame_topic
    queries=[dict(task='direct',topic=frame_topic(s),style=it['style'],avoid=payload['avoid']) for it,j,s in jobs]
    texts=engine.complete(queries,'frame',payload['seed']+28151,SamplingPolicy(**payload['policy']),
                          stats=state['routing'],trace=trace) if jobs else []
    if trace.get('separation',{}).get('model')=='impression02':
        # Retry only unusable whole-shot instructions, without changing cues, art or blocking.
        retry=[]
        for idx,((it,j,_),q,raw) in enumerate(zip(jobs,queries,texts,strict=True)):
            _,err,_=inspect(raw,q,it.get('cue'))
            if err:
                retry.append(idx)
                trace.setdefault('frame_rejected',[]).append(dict(index=it['index'],shot=j,raw=raw,error=err))
        if retry:
            def retry_prompt(**q):
                return c2v_frame.make_prompt(**q).replace('只回一行中文',
                    '五项各写不同信息。实现栏必须说明程序如何分层绘制，写出数值和单位，严禁重复构图。画笔和绘制工具留在画外。只回一行中文')
            fresh=engine.complete([queries[i] for i in retry],'frame',payload['seed']+28151+22541,
                SamplingPolicy(**payload['policy']),stats=state['routing'],trace=trace,prompt=retry_prompt)
            for idx,line in zip(retry,fresh,strict=True):texts[idx]=line
    passed=0
    trace['frame_direction']=[]
    for (it,j,s),q,raw in zip(jobs,queries,texts,strict=True):
        value,error,review=inspect(raw,q,it.get('cue'))
        if value:passed+=1
        s['frame_direction']=value
        if error or review:s['frame_review']=[error] if error else review
        trace['frame_direction'].append(dict(index=it['index'],shot=j,raw=raw,error=error,review=review))
    if payload.get('frame_mode')=='required' and (passed!=len(jobs) or not jobs):
        raise ValueError(f'Incomplete whole-shot direction: {passed}/{len(jobs)} usable')
    original=[it['index'] for it in items]
    if payload['rank']:items=prioritize(items)
    result.update(directions=items,selected=items[0]['index'] if items else None)
    state['frame_direction']=dict(enabled=True,requested=len(jobs),valid=passed,missing=len(jobs)-passed,
                                  sha256=identifier,original_order=original,order=[it['index'] for it in items])
    return result
