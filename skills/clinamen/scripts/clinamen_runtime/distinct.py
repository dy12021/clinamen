"""Optional local Code2Video design stage. Keep the selected apply, frame, staging and control models."""
import torch
from . import contrast, c2v_model
from .paths import model_dir
base=model_dir('judge')
from .c2v_flow import design
from .c2v_fields import record,norm,grams
from .sampling import SamplingPolicy
from .c2v_model import check_adapter
from itertools import combinations
tuned=model_dir('structure01')
c2v_model.PROFILES[contrast.VERSION]=contrast
def same(a,b):
    return norm(a['design']['principle'])==norm(b['design']['principle']) or norm(a['design']['technique'])==norm(b['design']['technique'])
@torch.inference_mode()
def transfer_issues(engine,cards):
    """Only flag explicit carry-over when both A/B orders agree. No lexical exclusions."""
    if not cards:return []
    engine.use('chat')
    tok=engine.tok;lm=engine.lm
    ids=[tok.encode(x,add_special_tokens=False) for x in 'AB']
    assert all(len(q)==1 for q in ids)
    seq=[]
    for c in cards:
        for order in [True,False]:
            p='A' if order else 'B'; q='B' if order else 'A'
            msg=(f'灵感来自「{c["cue"]}」，画法为「{c["style"]}」。这里只检查可迁移性。'
                f'若明确带入原物名称、专属部件或必须画出原物才能实现，选{p}。若是任意主体都能使用的几何、材质或受力规律，选{q}。只回答字母。')
            seq.append('<|im_start|>user\n'+msg+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n')
    vals=[]
    for j in range(0,len(seq),4):
        x=tok(seq[j:j+4],return_tensors='pt',padding=True,add_special_tokens=False).to(lm.device)
        y=lm(**x,use_cache=False,logits_to_keep=1).logits[:,-1,[r[0] for r in ids]].float()
        vals.extend((y[:,0]-y[:,1]).tolist())
    return [dict(index=c['index'],ab=v,ba=w,leaked=v>0>w) for c,v,w in zip(cards,vals[::2],vals[1::2],strict=True)]
@torch.inference_mode()
def collisions(engine,cards):
    if len(cards)<2:return []
    engine.use('chat')
    tok=engine.tok;lm=engine.lm
    letters=[tok.encode(c,add_special_tokens=False) for c in 'AB']
    assert all(len(t)==1 for t in letters)
    prompts=[]
    links=list(combinations(cards,2))
    for x,y in links:
        for l,r in ((x,y),(y,x)):
            u=l['design']['principle'];v=r['design']['principle']
            msg=('比较两种画法的主要组织结构与变化机制。忽略配色、装饰、题材和措辞。'
                 '假如对象相同，能否基本复用同一套几何构形和形变规则，只改局部细节？'
                 '只有两者主要构形和变化都相同才选A，否则选B。只答一个字母。\n甲：'+u+'\n乙：'+v)
            prompts.append('<|im_start|>user\n'+msg+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n')
    output=[]
    for j in range(0,len(prompts),4):
        inputs=tok(prompts[j:j+4],return_tensors='pt',padding=True,add_special_tokens=False).to(lm.device)
        vals=lm(**inputs,use_cache=False,logits_to_keep=1).logits[:,-1,[q[0] for q in letters]].float()
        output.extend((vals[:,0]-vals[:,1]).tolist())
    return [dict(left=x['index'],right=y['index'],ab=a,ba=b,repeated=same(x,y) or min(a,b)>0)
        for (x,y),a,b in zip(links,output[::2],output[1::2],strict=True)]
def distinct_stage(engine,key,payload,cues,stats,trace):
    if payload['style']:
        trace['separation']={'bypass':'locked-style'}
        return design(engine,key,payload,cues,stats,trace)
    meta=check_adapter(base,tuned,'chat')
    if meta['identity']['initial_lora']!=engine.info[key]['sha256']:raise ValueError('Wrong parent')
    engine.net.load_adapter(str(tuned),adapter_name='structure',is_trainable=False,local_files_only=True)
    engine.info['structure']=meta
    policy=SamplingPolicy(**payload['policy'])
    jobs=contrast.jobs(cues,payload['avoid'])
    if payload.get('cue'):
        for job in jobs:job['other']=''
    audit=trace['separation']=dict(weights=meta['sha256'],rounds=[],rejected=[])
    pending=list(range(len(cues)))
    locked=[]
    for turn in range(2):
        if not pending:break
        part=dict(indices=pending,round=turn,rivals=[jobs[i]['other'] for i in pending])
        raw=engine.complete([jobs[i] for i in pending],'structure',payload['seed']+541+turn*22541,policy,stats=stats,trace=trace,prompt=contrast.make_prompt)
        batch=[];retry=[]
        for j,line in zip(pending,raw,strict=True):
            r=record(line,jobs[j])
            if jobs[j]['other'] and norm(jobs[j]['other']) in norm(line):r['issues'].append('copied-rival')
            trace.setdefault('passes',[]).append(dict(task='design',index=j,turn=turn,**r))
            if r['issues']:retry.append(j);continue
            d=dict(zip(('technique','palette','principle'),r['fields'],strict=True))
            batch.append(dict(index=j,cue=cues[j],style='，'.join(r['fields']),design=d,shots=[]))
        part['transfer']=transfer_issues(engine,batch)
        leaks={r['index'] for r in part['transfer'] if r['leaked']}
        retry.extend(sorted(leaks))
        batch=[card for card in batch if card['index'] not in leaks]
        links=collisions(engine,locked+batch)
        part['checks']=links
        for card in batch:
            j=card['index']
            collision=next((v for v in links if v['right']==j and v['repeated'] and any(w['index']==v['left'] for w in locked)),None)
            if collision:
                retry.append(j)
                if not payload.get('cue'):jobs[j]['other']=cues[collision['left']]
                audit['rejected'].append(dict(index=j,round=turn,overlap=collision['left']))
            else:locked.append(card)
        part['kept']=[row['index'] for row in locked]
        audit['rounds'].append(part)
        pending=sorted(retry)
        if policy.sampling_scope in ('output','all') and policy.rank_min==policy.rank_max:break
    audit['unfilled']=pending
    return sorted(locked,key=lambda x:x['index'])
