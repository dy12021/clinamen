"""Local-only Code2Video. At most one 9B decoder is resident at a time."""
from .local_only import offline
offline()
import os,json,sys,gc,time
import torch
from pathlib import Path
from .c2v_model import Engine,digest
from .c2v_chat_model import ArtEngine
from .paths import device as compute_device, model_dir
from .c2v_paths import check_local, CHECKS
from .c2v_flow import design,apply,finish,bind
from .c2v_judge import score,predictor
from .sampling import SamplingPolicy

def release():
    gc.collect()
    torch.cuda.empty_cache()

def generate(payload):
    start=time.monotonic()
    device=compute_device()
    base=model_dir('base')
    chat=model_dir('judge')
    draw='direct' not in payload and not payload['style'] and not payload['cue']
    check_local(draw=draw,art='direct' not in payload,bind=payload['controls'])
    extra={}
    if payload['controls']:
        extra['bind']=model_dir('bind')
        control=CHECKS['bind']
    trace={};stats={'stages':{}}; checks={}; cues=[]
    if 'direct' in payload:
        engine=ArtEngine(chat,device,extra)
        directions=[dict(index=i,style=s['style'],shots=[dict(scene=s['scene'],drawing=s['drawing'],motion=s['motion'])])
                    for i,s in enumerate(payload['direct'])]
        state=dict(adapter='bind',device=device,backbone='Qwen3.5-9B',routing=stats,seed=payload['seed'])
        packaged=bind(engine,payload,dict(directions=directions,status=state,_trace=trace),control['sha256'])
        state['peak_mib']=round(torch.cuda.max_memory_allocated(device)/2**20,1)
        return dict(controls=[it['shots'][0]['control'] for it in packaged['directions']],status=state,_trace=trace)
    v1=model_dir('adapter')
    selected=CHECKS['art']
    folder=model_dir('art')
    state={'adapter':payload['adapter'],'sha256':selected['sha256'],'JUDGE':'off','device':device,
           'requested_policy':payload['requested_policy'],'routing':stats}
    if draw:
        source=Engine(base,device,v1,{})
        choices,diag,attempts=source.cues(payload['n'],payload['seed'],SamplingPolicy(**payload['policy']),
            ' '.join(payload['scenes']+[payload['next_scene']]),payload['avoid'])
        cues=choices
        state.update(cue_sampling=diag,cue_sha256=source.info['v1']['sha256'])
        trace.update(cue_attempts=attempts,cues=cues)
    elif payload['cue']:
        cues=[payload['cue']]*payload['n']
    if draw:
        del source
        release()
    engine=ArtEngine(chat,device,{'art':folder,**extra})
    state['backbone']='Qwen3.5-9B'
    state['start_generation_s']=round(time.monotonic()-start,3)
    items=design(engine,'art',payload,cues,stats,trace)
    state['designs']=len(items) if not payload['style'] else 0
    items=apply(engine,'art',payload,items,stats,trace)
    if items and (payload['judge']!='off' or extra):
        if payload['judge']!='off':
            checks=score(items,predictor(engine))
            state['JUDGE']='qwen-9b-text'
            if draw:
                from . import c2v_transfer
                head=c2v_transfer.read_projection(CHECKS,chat,selected['sha256'])
                if head is not None:
                    state['transfer_review']=c2v_transfer.assess(engine,items,checks,head)
                    from . import c2v_notice
                    note=c2v_notice.read_notice(CHECKS,head)
                    if note is not None:
                        state['transfer_review']['advisory']=c2v_notice.advise(engine,items,checks,note)
    result=finish(payload,items,checks,state,trace)
    notice=state.get('transfer_review',{}).get('advisory')
    if notice:
        kept={item['index'] for item in result['directions']}
        notice['inspect_indices']=[i for i in notice['inspect_indices'] if i in kept]
    if extra:bind(engine,payload,result,control['sha256'])
    state['peak_mib']=round(torch.cuda.max_memory_allocated(device)/2**20,1)
    return result

if __name__=='__main__':
    data=json.loads(sys.stdin.buffer.read().decode('utf-8-sig'))
    print(json.dumps(generate(data),ensure_ascii=True,allow_nan=False))
