"""Two-pass art direction followed by an execution prompt and two-order text comparison. Inference is offline; all outputs are data."""
from .paths import model_dir,check_role,device,interpreter,SCRIPTS
from .c2v_paths import check_local,verify_template
from . import vibe_format as vf
from pathlib import Path
import json,subprocess,sys,os
def read(p):return json.loads(Path(p).read_text('utf-8-sig'))
def write(p,data):Path(p).write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False),'utf8')

def parse_fields(text,domain):
    """Recognize only named field boundaries. Never manufacture a missing field."""
    import re
    labels=vf.fields[domain]
    for label in labels[1:]:
        text=re.sub(r'[，,|｜]\s*(?='+re.escape(label)+r'=)','｜',text)
    parts=text.split('｜')
    valid=len(parts)==len(labels) and all(
        v.startswith(k+'=') and len(v.split('=',1)[1].strip())>=3 and v.count('=')==1
        for k,v in zip(labels,parts))
    return text,valid

class Engine:
    def __init__(self):
        from .local_only import offline
        offline()
        import torch
        from peft import PeftModel
        from .associate import load
        self.device=device()
        check_local(draw=False,art=False,bind=False)
        verify_template(vf.VERSION)
        base=model_dir('judge')
        raw,self.tok=load(base,self.device)
        for k in ['prompt','review']:
            p=check_role(k)
            if k=='prompt':self.model=PeftModel.from_pretrained(raw,str(p),adapter_name='vibe_prompt',is_trainable=False)
            else:self.model.load_adapter(str(p),adapter_name='vibe_review',is_trainable=False)
        self.model.eval()
    def inputs(self,items):
        return self.tok([vf.make_prompt(**x) for x in items],return_tensors='pt',padding=True,add_special_tokens=False).to(self.device)
    def choose(self,items,tuned=True):
        import torch,contextlib
        net=self.model
        net.set_adapter('vibe_review')
        keys=[self.tok.encode(x,add_special_tokens=False) for x in ('A','B')]
        assert len(keys[0])==len(keys[1])==1
        ids=[k[0] for k in keys]
        scores=[]
        with torch.inference_mode(),(contextlib.nullcontext() if tuned else net.disable_adapter()):
            for start in range(0,len(items),4):
                x=self.inputs(items[start:start+4])
                logits=net(**x,logits_to_keep=1,use_cache=False).logits[:,-1].float()[:,ids]
                scores.extend((logits[:,0]-logits[:,1]).cpu().tolist())
        return scores
    def generate(self,items,tuned=True):
        import torch,contextlib
        net=self.model
        net.set_adapter('vibe_prompt')
        lines=[]
        with torch.inference_mode(),(contextlib.nullcontext() if tuned else net.disable_adapter()):
            for start in range(0,len(items),3):
                x=self.inputs(items[start:start+3])
                tokens=net.generate(**x,do_sample=False,max_new_tokens=130,pad_token_id=self.tok.pad_token_id)
                for row,z in zip(items[start:start+3],tokens[:,x.input_ids.shape[1]:]):
                    out=self.tok.decode(z,skip_special_tokens=True).strip()
                    out,ok=parse_fields(out,row['domain'])
                    lines.append(dict(text=out,structured=ok,truncated=self.tok.eos_token_id not in z.tolist()))
        return lines
def production(domain,topic,output,seed=None,n=4):
    if domain not in vf.fields or not isinstance(topic,str) or not topic.strip():
        raise ValueError('Specify video, coding or code2video and a non-empty prompt')
    if type(n)!=int or not 2<=n<=6:raise ValueError('n must be 2..6')
    dest=Path(output).resolve()
    if dest.exists():raise FileExistsError(dest)
    data=dict(domain=domain,topic=topic,output=str(dest),seed=seed,n=n)
    child=subprocess.run([interpreter(),'-B','-X','utf8','-m','clinamen_runtime.vibe'],cwd=SCRIPTS,
         env={**os.environ,'HF_HUB_OFFLINE':'1','HF_DEACTIVATE_ASYNC_LOAD':'1'},
         input=json.dumps(data,allow_nan=False).encode(),capture_output=True,
         creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=float(os.getenv('CLINAMEN_VIBE_TIMEOUT','1200')))
    if child.returncode:raise RuntimeError(child.stderr.decode('utf8','replace')[-1800:])
    return read(dest/'route.json')

def _worker(domain,topic,output,seed,n):
    dest=Path(output).resolve()
    if dest.exists():raise FileExistsError('use a fresh output directory')
    dest.mkdir(parents=True)
    from .c2v_api import request, execute
    from .sampling import SamplingPolicy
    for role in ('art','impression02','prompt','review'):
        check_role(role)
    # Keep cues and rejected candidates out of the execution prompt.
    data=request(topic,n=n,seed=seed,judge_mode='off',frame_mode='off',abstraction='impression02',
                 policy=SamplingPolicy(top_p=.90))
    data['design_only']=True
    look=execute(data,trace=dest/'creative.json')
    jobs=[dict(task='prompt',domain=domain,topic=topic,style=r['style']) for r in look['directions']]
    if not jobs:
        write(dest/'route.json',dict(input=[],outputs=[],comparisons=[],selection=None,usable_indices=[],
            decision='no_valid',draw_seed=data['seed']))
        return
    engine=Engine()
    res=engine.generate(jobs)
    output={'input':jobs,'outputs':res,'comparisons':[],'selection':None,'draw_seed':data['seed']}
    write(dest/'route.json',output)
    kept=[i for i,r in enumerate(res) if r['structured'] and not r['truncated']]
    ranking={i:0 for i in kept}
    for u,i in enumerate(kept):
        for j in kept[u+1:]:
            if res[i]['text']==res[j]['text']:continue
            batch=[dict(task='review',domain=domain,style='依照需求比较两个方案，不预先指定画法',topic=topic,a=res[m]['text'],b=res[p]['text']) for m,p in [(i,j),(j,i)]]
            x,y=engine.choose(batch)
            # Both orderings have to choose the same candidate before a vote counts.
            win=i if x>0>y else j if y>0>x else None
            if win is not None:ranking[win]+=1
            output['comparisons'].append(dict(i=i,j=j,ab=x,ba=y,winner=win))
    leaders=[k for k in kept if ranking[k]==max(ranking.values())]
    if len(kept)>1 and len(leaders)==1:output['selection']=leaders[0]
    output['usable_indices']=kept
    output['decision']='no_valid' if not kept else 'single_no_vote' if len(kept)==1 else 'manual_review' if output['selection'] is None else 'advisory'
    write(dest/'route.json',output)
    print(output['decision'],len(kept),output['selection'],flush=True)

if __name__=='__main__':
    _worker(**json.load(sys.stdin))
