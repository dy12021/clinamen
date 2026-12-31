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
from .paths import check_role
from . import c2v_staging, c2v_direction
from .c2v_flow import design,apply,finish,bind
from .c2v_judge import score,predictor
from .sampling import SamplingPolicy

def _review_structure(result):
    """Surface literal fragments and repeated method names. Preserve generation and order."""
    from collections import defaultdict
    import unicodedata
    def norm(text):
        return "".join(c for c in unicodedata.normalize("NFKC", text).casefold() if c.isalnum())
    pieces = defaultdict(set)
    source = []
    for item in result["directions"]:
        cue = norm(item.get("cue") or "")
        method = norm((item.get("design") or {}).get("technique") or "")
        if cue and method:
            overlap = sorted(set(method) & set(cue))
            if overlap:
                source.append(dict(index=item["index"], shared=overlap))
            for i in range(len(method) - 1):
                pieces[method[i:i+2]].add(item["index"])
    result["status"]["inspect_structure"] = {
        "source_fragments": source,
        "repeated_method_fragments": {k: sorted(v) for k, v in pieces.items() if len(v) > 1},
        "advisory": True,
    }


def release():
    gc.collect()
    torch.cuda.empty_cache()

def generate(payload):
    start=time.monotonic()
    device=compute_device()
    base=model_dir('base')
    chat=model_dir('judge')
    draw='direct' not in payload and not payload['style'] and not payload['cue']
    staged=payload.get('staging',False)
    propose=draw or (staged and not payload.get('cue'))
    check_local(draw=propose,art='direct' not in payload,bind=payload['controls'])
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
        state['peak_mib']=(round(torch.cuda.max_memory_allocated(device)/2**20,1) if str(device).startswith('cuda') else None)
        return dict(controls=[it['shots'][0]['control'] for it in packaged['directions']],status=state,_trace=trace)
    v1=model_dir('adapter')
    selected=CHECKS['art']
    folder=model_dir('art')
    state={'adapter':payload['adapter'],'sha256':selected['sha256'],'JUDGE':'off','device':device,
           'requested_policy':payload['requested_policy'],'routing':stats}
    frame=c2v_direction.resolve(None,payload,selected['sha256'],state)
    if frame is not None:extra['frame']=frame
    mode=payload.get('abstraction','auto')
    if mode=='auto':
        mode='impression02' if (model_dir('impression02')/'adapter_model.safetensors').is_file() else 'original'
    if payload.get('style'):
        mode='original'
    state['abstraction']=mode
    stage,context=design,None
    if mode=='impression02':
        check_role(mode)
        from .abstract_stage import separate_stage, staging_context
        stage,context=separate_stage,staging_context
    elif mode=='structure01':
        check_role(mode)
        from .distinct import distinct_stage
        stage=distinct_stage
    elif mode!='original':
        raise ValueError('Unknown abstraction model')
    source=None
    if propose:
        source=Engine(base,device,v1,{})
    if draw:
        choices,diag,attempts=source.cues(payload['n'],payload['seed'],SamplingPolicy(**payload['policy']),
            ' '.join(payload['scenes']+[payload['next_scene']]),payload['avoid'])
        cues=choices
        state.update(cue_sampling=diag,cue_sha256=source.info['v1']['sha256'])
        trace.update(cue_attempts=attempts,cues=cues)
    elif payload['cue']:
        cues=[payload['cue']]*payload['n']
    if staged:
        stage_cues=c2v_staging.sample_cues(source,payload,cues,state,trace)
    if propose:
        del source
        release()
    engine=ArtEngine(chat,device,{'art':folder,**extra})
    state['backbone']='Qwen3.5-9B'
    state['start_generation_s']=round(time.monotonic()-start,3)
    items=stage(engine,'art',payload,cues,stats,trace)
    state['designs']=len(items) if not payload['style'] else 0
    if payload.get('design_only'):
        if mode!='impression02' or staged or payload['controls'] or frame is not None:
            raise ValueError("Design-only requests use the two-pass instruction adapter")
        return dict(directions=items, status=state, _trace=trace)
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
    if 'bind' in extra:bind(engine,payload,result,control['sha256'])
    if staged:
        if context is not None:
            spatial=context(engine,payload,result,stage_cues)
            c2v_staging.stage(engine,payload,result,spatial,originals=stage_cues)
        else:
            c2v_staging.stage(engine,payload,result,stage_cues)
    if 'frame' in extra:
        c2v_direction.direct(engine,payload,result,engine.info['frame']['sha256'])
    if 'separation' in trace:
        sep=trace['separation']
        state['structure']={k:sep[k] for k in ('model','weights','unfilled') if k in sep}
        state['structure']['rejected_count']=len(sep.get('rejected',[]))
        _review_structure(result)
    state['peak_mib']=(round(torch.cuda.max_memory_allocated(device)/2**20,1) if str(device).startswith('cuda') else None)
    return result

if __name__=='__main__':
    data=json.loads(sys.stdin.buffer.read().decode('utf-8-sig'))
    print(json.dumps(generate(data),ensure_ascii=True,allow_nan=False))
