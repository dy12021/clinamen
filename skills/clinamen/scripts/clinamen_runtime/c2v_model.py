"""Shared GPU operations for fitting checks, paired evaluation and Code2Video inference."""
import hashlib,json
from pathlib import Path
import torch
from . import c2v_frame, c2v_prompt, c2v_spec, c2v_chat, c2v_art, c2v_bind
PROFILES={m.VERSION:m for m in (c2v_frame,c2v_prompt,c2v_spec,c2v_chat,c2v_art,c2v_bind)}
from .associate import load,rank_pool
from peft import PeftModel
from .sampling import SamplingPolicy
from .decoding import decode_lines
from .open_vocab import propose
from .stylewords import forbidden
from .paths import verify_adapter, ADAPTER_SHA256, CATALOG
from .c2v_paths import CHECKS, verify_template

def digest(file):
    return hashlib.sha256(Path(file).read_bytes()).hexdigest()

def check_adapter(base,folder,kind):
    # V1 and the instruction adapters have different prompt templates.
    if kind=='v1':
        verify_adapter(Path(folder))
        return {'template':'clinamen-v1','sha256':ADAPTER_SHA256}
    fingerprint=digest(Path(folder)/'adapter_model.safetensors')
    role=next((r for r in ('art','bind','frame','impression02','structure01') if CHECKS[r]['sha256']==fingerprint),None)
    if not role:raise ValueError('Unknown Code2Video adapter')
    data=CHECKS[role]
    if digest(Path(folder)/'adapter_config.json')!=data['config_sha256']:
        raise ValueError('Wrong adapter configuration')
    verify_template(data['template'])
    return data

class Engine:
    """One shared text model. Only v1 draws cues. Switch adapters without reloading the base."""
    def __init__(self,base,device,first,additional):
        meta=check_adapter(base,first,'v1')
        self.info={'v1':meta}
        for key,path in additional.items():
            if key=='v1':raise ValueError('Reserved adapter name')
            self.info[key]=check_adapter(base,path,'c2v')
        lm,self.tok=load(str(base),device)
        self.net=PeftModel.from_pretrained(lm,str(first),local_files_only=True,adapter_name='v1',is_trainable=False)
        for key,path in additional.items():
            self.net.load_adapter(str(path),adapter_name=key,is_trainable=False,local_files_only=True)
        self.net.eval()
        self.lm=self.net.get_base_model()
        count=sum('lora_' in n for n,_ in self.lm.named_parameters())
        if count!=len(self.info)*84:raise RuntimeError(f'Unexpected LoRA tensor count {count}')
        self.active=None
        self.use('v1')
        self.prompt=c2v_spec.make_prompt
    def use(self,name):
        if name not in self.info: raise ValueError('Unknown code2video adapter')
        if name!=self.active:
            self.net.set_adapter(name)
            self.net.requires_grad_(False).eval()
            self.active=name
    @torch.inference_mode()
    def cues(self,n,seed,policy,topic,avoid):
        self.use('v1')
        return propose(self.lm,self.tok,n,seed,policy,topic,forbidden(avoid))
    @torch.inference_mode()
    def complete(self,rows,key,seed,policy=SamplingPolicy(), *,limit=4,stats=None,trace=None,prompt=None):
        self.use(key)
        assert 0<len(rows) and len({r['task'] for r in rows})==1
        mode=rows[0]['task']
        stats=stats if stats is not None else {}
        trace=trace if trace is not None else {}
        if prompt is None:
            profile=PROFILES.get(self.info[key]['template'])
            prompt=profile.make_prompt if profile else self.prompt
        prompts=[prompt(**row) for row in rows]
        raw=[]
        for i in range(0,len(prompts),limit):
            seq=prompts[i:i+limit]
            if mode in ('bind','direct') and policy.sampling_scope not in ('output','all'):
                inp=self.tok(seq,return_tensors='pt',add_special_tokens=False,padding=True).to(self.lm.device)
                ids=self.lm.generate(**inp,do_sample=False,max_new_tokens=252 if mode=='direct' else 72,stop_strings=['\n'],tokenizer=self.tok,
                                     pad_token_id=self.tok.pad_token_id)[:,inp.input_ids.shape[1]:]
                part=stats.setdefault('stages',{}).setdefault(mode,dict(tokens=0,method='greedy'))
                part['tokens']+=int((ids!=self.tok.pad_token_id).sum())
                raw.extend(self.tok.batch_decode(ids,skip_special_tokens=True))
            else:
                limit_tokens={'direct':252,'design':84,'bind':72,'staging':300}.get(mode,132)
                raw.extend(decode_lines(self.lm,self.tok,seq,seed+i,policy,mode,stats,trace,limit_tokens))
        return raw
    @torch.inference_mode()
    def rank(self,topic,options):
        self.use('v1')
        return rank_pool(self.lm,self.tok,options,'给「'+topic+'」选出最贴合原主体、让画风参与动作且可用代码实现的方案。', True)[0]
