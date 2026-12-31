"""Two independent generations. A retry keeps the sampled cue and changes the sensory question."""
from .imprint import mount,batch,projection
from .c2v_fields import NAMES,norm
from .sampling import SamplingPolicy
from .c2v_flow import design

def repeats(a,b):
    # Require a common material marker in both the impression and the technique
    # and a common palette marker. Compare text produced at run time only.
    ta,pa,ra=map(norm,a['fields']);tb,pb,rb=map(norm,b['fields'])
    def forms(row):
        s,_,l=(norm(f.split('=',1)[1]) for f in row['impression'].split('｜'))
        return set(s),set(l)
    sa,la=forms(a);sb,lb=forms(b)
    return ta==tb or ra==rb or (bool(sa&sb&set(ta)&set(tb)) and bool(la&lb&set(pa)&set(pb)))

def spatial_prompt(cue,**_):
    from .c2v_prompt import clean
    text=(f'只在心里想象「{clean(cue,60)}」的空间关系，把这种关系转译为可以拍任意主体的摄影方法。'
          '依次说明前后景的相对分布、遮挡如何变化、镜头怎样运动。不写任何具体事物、地点、部件、人物或其名称，'
          '只写方位、距离、比例和相对运动。只答一行中文短语，约三十个字，逗号分隔，不加标题。')
    return '<|im_start|>user\n'+text+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'

def staging_context(engine,payload,result,stage_cues):
    from .stylewords import forbidden
    trace=result['_trace']
    if payload.get('cue'):
        senses=trace['separation']['impressions']
        return [senses.get(i,'') for i in range(len(stage_cues))]
    frames=['']*len(stage_cues)
    pending=[r['index'] for r in result['directions'] if r['index']<len(stage_cues)]
    policy=SamplingPolicy(**payload['policy'])
    if policy.sampling_scope not in ('output','all'):policy=SamplingPolicy(sampling_scope='output',top_p=.93)
    audit=trace['spatial_abstraction']=[]
    for turn in range(2):
        if not pending:break
        jobs=[dict(task='spatial',cue=stage_cues[i]) for i in pending]
        rows=engine.complete(jobs,'chat',payload['seed']+50017+turn*373,policy,
            stats=result['status']['routing'],trace=trace,prompt=spatial_prompt)
        for i,line in zip(pending,rows,strict=True):
            q=line.strip()
            valid=(10<=len(q)<=90 and not any(ch in q for ch in '\n<>｜|=：')
                   and norm(stage_cues[i]) not in norm(q)
                   and not any(k in q.casefold() for k in forbidden(payload['avoid'])))
            audit.append(dict(index=i,turn=turn,raw=line,valid=valid))
            if valid:frames[i]=q
        pending=[i for i in pending if not frames[i]]
    return frames

def separate_stage(engine,key,payload,cues,stats,trace):
    from .distinct import transfer_issues,collisions
    if payload['style']:
        trace['separation']={'bypass':'locked-style'}
        return design(engine,key,payload,cues,stats,trace)
    meta=mount(engine)
    audit=trace['separation']=dict(model='impression02',weights=meta['sha256'],rounds=[],rejected=[])
    policy=SamplingPolicy(**payload['policy'])
    pending=list(range(len(cues)))
    kept={};sources={}
    for turn in range(3):
        if not pending:break
        part=dict(indices=pending,round=turn)
        rows=batch(engine,[cues[i] for i in pending],payload['seed']+22541*turn,policy,stats,trace,payload['avoid'],axis=turn)
        projection(engine,rows,engine.info[key]['sha256'])
        cards={}
        for i,r in zip(pending,rows,strict=True):
            r['index']=i
            if r.get('transfer_veto'):r['issues'].append('projection')
            if r['issues']:continue
            fields=dict(zip(NAMES['design'],r['fields'],strict=True))
            cards[i]=dict(index=i,cue=cues[i],design=fields,style='，'.join(r['fields']),shots=[])
        tests=part['transfer']=transfer_issues(engine,list(cards.values()))
        leaks={x['index'] for x in tests if x['leaked']}
        links=part['checks']=collisions(engine,[*kept.values(),*(c for i,c in cards.items() if i not in leaks)])
        for i,r in zip(pending,rows,strict=True):
            if i in leaks:r['issues'].append('semantic-transfer')
            if not r['issues']:
                for k,s in sources.items():
                    if repeats(r,s) or any(x['repeated'] and x['left']==k and x['right']==i for x in links):
                        r['issues'].append('collision');r['overlap']=k;break
            if r['issues']:
                audit['rejected'].append(dict(index=i,round=turn,issues=r['issues'],overlap=r.get('overlap')))
            else:
                kept[i]=cards[i];sources[i]=r
            trace.setdefault('passes',[]).append(dict(task='design',turn=turn,**r))
        part['kept']=list(kept)
        audit['rounds'].append(part)
        pending=[i for i in pending if i not in kept]
    audit['unfilled']=pending
    audit['impressions']={i:r['impression'] for i,r in sources.items()}
    return [kept[i] for i in sorted(kept)]
