"""One art direction, many shots. Both stages can be ablated for measurement."""
from .c2v_fields import NAMES,record,norm
from .c2v_select import order
from .sampling import SamplingPolicy

def attempt(engine,key,reqs,seed,policy,stats,trace):
    if not reqs:return {}
    task=reqs[0][1]['task']
    out={}
    for turn in range(2):
        if not reqs:break
        responses=engine.complete([r for _,r in reqs],key,seed+turn*22541,policy,stats=stats,trace=trace)
        again=[]
        for (idx,r),text in zip(reqs,responses,strict=True):
            rec=record(text,r)
            trace.setdefault('passes',[]).append(dict(task=task,index=idx,turn=turn,**rec))
            if set(rec['issues'])-{'no-literal-anchor'}:
                again.append((idx,r));continue
            out[idx]=dict(zip(NAMES[task],rec['fields'],strict=True))
        # A deterministic policy cannot gain diversity from another seed.
        if policy.sampling_scope in ('output','all') and policy.rank_min==policy.rank_max:break
        reqs=again
    return out

def design(engine,key,payload,cues,stats,trace):
    style=payload['style']
    if style:return [dict(index=i,style=style,shots=[]) for i in range(payload['n'])]
    reqs=[(i,dict(task='design',cue=cue,avoid=payload['avoid'])) for i,cue in enumerate(cues)]
    cards=attempt(engine,key,reqs,payload['seed']+541,SamplingPolicy(**payload['policy']),stats,trace)
    out=[];seen=set()
    for i,fields in sorted(cards.items()):
        text='，'.join(fields.values())
        if norm(text) in seen or len(text)>200:continue
        seen.add(norm(text))
        out.append(dict(index=i,cue=cues[i],style=text,design=fields,shots=[]))
    return out

def apply(engine,key,payload,items,stats,trace):
    policy=SamplingPolicy(**payload['policy'])
    shots=payload['scenes']
    for shot,(scene,nxt) in enumerate(zip(shots,shots[1:]+[payload['next_scene']],strict=True)):
        if not items:break
        trace.setdefault('scene_batches',[]).append(dict(scene=shot,start=len(trace.get('passes',[]))))
        reqs=[(it['index'],dict(task='apply',topic=scene,next_scene=nxt,style=it['style'],
                              cue=it.get('cue',''),avoid=payload['avoid'])) for it in items]
        usable=attempt(engine,key,reqs,payload['seed']+2701+shot*1303,policy,stats,trace)
        items=[it for it in items if it['index'] in usable]
        for it in items:
            it['shots'].append(dict(scene=scene,next_scene=nxt,**usable[it['index']]))
    return items

def finish(payload,items,checks,status,trace):
    scores={idx:r['score'] for idx,r in checks.items()}
    trace['checks']=checks
    trace['before_judge']=items
    kept=[item for item in items if not checks.get(item['index'],{}).get('veto')]
    ranked=order(kept,scores,rank=payload['rank'])
    status.update(requested=payload['n'],seed=payload['seed'],eligible=len(items),vetoes=len(items)-len(kept),
                  kept=len(ranked),rank=payload['rank'],output='plans' if ranked else 'empty',
                  cue_source='locked-style' if payload['style'] else 'manual' if payload['cue'] else 'model',
                  sampling=payload['policy'])
    if not ranked:status['reason']='all-vetoed' if items else 'no-complete-direction'
    return dict(medium='code2video',selected=ranked[0]['index'] if ranked else None,
                directions=ranked,status=status,_trace=trace)

def bind(engine,payload,result,identifier):
    from .c2v_curve import parse_curve,label_prefix,follows
    from .stylewords import forbidden
    from copy import deepcopy
    # The optional projection never rewrites the raw model proposals or changes their order.
    trace=result['_trace']
    result['directions']=deepcopy(result['directions'])
    pairs=[(it,j,shot) for it in result['directions'] for j,shot in enumerate(it['shots'])]
    reqs=[dict(task='bind',topic=s['scene'],style=it['style'],drawing=s['drawing'],motion=s['motion'])
          for it,j,s in pairs]
    policy=SamplingPolicy(**payload['policy'])
    state=result['status']
    originals=payload.get('direct',[{} for _ in reqs])
    prefixes=[label_prefix(r['driver'],r['parameter']) if 'driver' in r else '' for r in originals]
    opts={}
    if any(prefixes):
        from . import c2v_bind
        for q,prefix in zip(reqs,prefixes,strict=True):q['prefix']=prefix
        def specified(prefix='',**q):return c2v_bind.make_prompt(**q)+prefix
        opts['prompt']=specified
    texts=engine.complete(reqs,'bind',payload['seed']+15331,policy,stats=state['routing'],trace=trace,**opts) if pairs else []
    trace['curves']=[]
    passed=0
    for (it,j,s),raw,source,prefix in zip(pairs,texts,originals,prefixes,strict=True):
        curve=parse_curve(prefix+raw)
        why=None if curve else 'format'
        if curve and not follows(curve,source.get('trend')):
            why='trend';curve=None
        if curve and any(v in (curve['driver']+curve['parameter']).casefold() for v in forbidden(payload['avoid'])):
            why='avoid';curve=None
        if curve:passed+=1
        trace['curves'].append(dict(index=it['index'],shot=j,raw=raw,error=why,prefix=prefix))
        s['control']=curve
    state['controls']=dict(requested=len(pairs),valid=passed,missing=len(pairs)-passed,sha256=identifier)
    if 'direct' in payload:
        state['controls'].update(user_labels=[bool(p) for p in prefixes],
                                 errors=[q['error'] for q in trace['curves']])
    return result
