"""CPU-side argument validation and isolated local Code2Video worker entry."""
import json,os,secrets,subprocess,sys,time
from pathlib import Path
from .sampling import SamplingPolicy
from .stylewords import forbidden
from .c2v_prompt import clean
from .paths import SCRIPTS, interpreter

def checked(value,n,label,optional=False):
    if not isinstance(value,str) or ('<|' in value or '|>' in value):
        raise ValueError('无效的'+label)
    v=clean(value,n)
    if not optional and not v:raise ValueError(label+'不能为空')
    return v

def request(topic,n=3,seed=None,*,style='',avoid='',cue=None,shots=None,next_scene='',rank=True,
            judge_mode='auto',adapter=None,policy=None,controls=False,frame_mode='auto',staging=False,abstraction='auto'):
    if abstraction not in ('auto','original','impression02','structure01'):
        raise ValueError('Unknown abstraction')

    if type(staging)!=bool or staging and adapter=='c2v-base':
        raise ValueError('staging must be a bool and requires the c2v instruction backend when enabled')
    if frame_mode not in ('auto','off','required'):raise ValueError('Unknown frame_mode')
    if adapter=='c2v-base' and frame_mode=='required':raise ValueError('Whole-shot direction requires c2v')
    if type(n)!=int or not 1<=n<=12:raise ValueError('n must be 1..12')
    if seed is not None and type(seed)!=int:raise ValueError('seed must be an integer')
    if type(rank)!=bool or type(controls)!=bool:raise ValueError('rank and controls must be bool')
    if not isinstance(shots,(list,tuple,type(None))) or (shots and len(shots)>11):
        raise ValueError('shots must contain at most 11 additional scenes')
    scenes=[checked(x,220,'场景') for x in [topic,*(shots or [])]]
    style=checked(style,200,'指定画风',True)
    avoid=checked(avoid,100,'排除项',True)
    nxt=checked(next_scene,220,'下一场景',True)
    if cue is not None: cue=checked(cue,60,'指定引子')
    if style and cue:raise ValueError('指定画风会跳过提词和画风设计，不能同时指定引子')
    if any(x in (style+' '+(cue or '')).casefold() for x in forbidden(avoid)):
        raise ValueError('指定画风或引子包含排除项')
    if judge_mode not in ('auto','text','off'):raise ValueError('Code2Video supports auto, text and off judging')
    if adapter not in (None,'c2v'):raise ValueError('Code2Video uses its own adapter. Use coding2video for v1 keywords.')
    policy=policy or SamplingPolicy()
    requested=policy.as_dict()
    actual=policy.as_dict()
    if (style or cue) and policy!=SamplingPolicy() and policy.sampling_scope in ('cue','cue_start'):
        if cue or policy.sampling_scope=='cue_start':
            raise ValueError('No automatic cue in this request. Use --sampling-scope output or all.')
        actual['sampling_scope']='output'
    return dict(scenes=scenes,next_scene=nxt,style=style,cue=cue,avoid=avoid,
        n=n,controls=controls,abstraction=abstraction,frame_mode=frame_mode,staging=staging,seed=secrets.randbits(48) if seed is None else seed,
        adapter=adapter or 'c2v',rank=rank,judge=judge_mode,requested_policy=requested,policy=actual)

def run(*args,trace=None,**kw):
    return execute(request(*args,**kw),trace)


def bind_request(shots, *, style='', avoid='', seed=None, **sampling):
    """Map existing, editable shot descriptions to curves without generating new styles or actions."""
    if not isinstance(shots,(tuple,list)) or not 1<=len(shots)<=48:
        raise ValueError('Expected 1..48 existing shots')
    if seed is not None and type(seed)!=int:raise ValueError('seed must be an integer')
    if 'sampling_scope' in sampling:
        raise ValueError('Direct binding has only one stage. Pass sampling options directly.')
    policy=SamplingPolicy(sampling_scope='output',**sampling) if sampling else SamplingPolicy()
    from .c2v_curve import label_prefix
    common=checked(style,200,'指定画风',True)
    rows=[]
    for s in shots:
        if not isinstance(s,dict):raise ValueError('Each shot must be a mapping')
        if s.get('style') and common and checked(s['style'],200,'画风')!=common:
            raise ValueError('Multiple incompatible styles in one shot')
        row=dict(scene=checked(s.get('scene'),220,'场景'),style=checked(s.get('style') or common,200,'画风'),
                 drawing=checked(s.get('drawing'),100,'部位画法'),motion=checked(s.get('motion'),120,'联动'))
        if 'driver' in s or 'parameter' in s:
            row['driver']=checked(s.get('driver'),30,'动作量')
            row['parameter']=checked(s.get('parameter'),30,'绘制量')
            label_prefix(row['driver'],row['parameter'])
        if 'trend' in s:
            if s['trend'] not in ('up','down'):raise ValueError('trend must be up or down')
            row['trend']=s['trend']
        rows.append(row)
    return dict(direct=rows,scenes=[s['scene'] for s in rows],controls=True,
                seed=secrets.randbits(48) if seed is None else seed,avoid=checked(avoid,100,'排除项',True),
                policy=policy.as_dict(),n=1)

def execute(payload,trace=None):
    path=Path(trace) if trace is not None else None
    if path and path.exists():raise FileExistsError(str(path))
    if path:path.parent.mkdir(parents=True,exist_ok=True)
    python=interpreter()
    timeout=float(os.getenv('CLINAMEN_C2V_TIMEOUT',480+180*len(payload['scenes'])*((payload['n']+3)//4)))
    started=time.monotonic()
    child=subprocess.run([python,'-B','-X','utf8','-m','clinamen_runtime.c2v_worker'],cwd=SCRIPTS,
        input=json.dumps(payload).encode(),capture_output=True,timeout=timeout,
        env={**os.environ,'HF_DEACTIVATE_ASYNC_LOAD':'1','HF_HUB_OFFLINE':'1'},
        creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if child.returncode:
        raise RuntimeError('Code2Video inference failed '+str(child.returncode)+' '+child.stderr.decode('utf8','replace')[-1100:])
    result=json.loads(child.stdout.decode('utf8').strip().splitlines()[-1])
    result['status']['elapsed_seconds']=round(time.monotonic()-started,3)
    if path:
        with path.open('x',encoding='utf8') as f:
            json.dump(dict(request=payload,**result),f,indent=2,ensure_ascii=False,allow_nan=False)
    result.pop('_trace',None)
    if result['status'].get('abstraction')=='impression02':
        for row in result['directions']:
            row.pop('cue',None)
            row.pop('staging_cue',None)
        result['status']['art_cue_visibility']='trace-only'
    return result
