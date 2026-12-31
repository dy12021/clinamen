"""Local inference only: Qwen text decoder + a position-balanced choice head."""
from .local_only import offline
offline()
import argparse
import json
import random
import re
from pathlib import Path
import torch
from transformers import AutoTokenizer, Qwen3_5ForCausalLM
from .stylewords import tidy, forbidden
from .sampling import SamplingPolicy
from .open_vocab import propose
from .decoding import decode_lines
from .templates import make_prompt, VERSION, clean, context
import time
from .memory import WordMemory

EXAMPLES=[line.split("\t") for line in Path(__file__).with_name("examples.tsv").read_text(encoding="utf8").splitlines() if line]

def prompt(mode, topic, word):
    return make_prompt(mode, topic, cue=word)

class ChoiceHead(torch.nn.Module):
    """Project final hidden states onto a few answer rows, then undo rotations."""
    def __init__(self,lm,tok):
        super().__init__()
        self.lm=lm
        self.tok=tok

    @torch.inference_mode()
    def rank(self,questions,options):
        n=len(options)
        if n==1:
            return [[options[0]] for q in questions]
        keys="ABCDE"[:n]
        indices=[self.tok.encode(c,add_special_tokens=False) for c in keys]
        assert n==len(indices) and all(len(ii)==1 for ii in indices)
        weight=self.lm.lm_head.weight[[ii[0] for ii in indices]].float()
        prompts=[]
        for q in questions:
            for shift in range(n):
                menu="\n".join(c+". "+options[(i+shift)%n] for i,c in enumerate(keys))
                prompts.append(q+"\n"+menu+"\n最合适的选项是：")
        rows=[]
        for i in range(0,len(prompts),5):
            batch=self.tok(prompts[i:i+5],return_tensors="pt",padding=True).to(self.lm.device)
            h=self.lm.model(**batch,use_cache=False).last_hidden_state[:,-1].float()
            rows.append(torch.nn.functional.linear(h,weight))
        z=torch.cat(rows).view(len(questions),n,n)
        scores=torch.stack([z[:,i].roll(i,dims=-1) for i in range(n)]).mean(0)
        # A weak prior protects clean cue matches, without fixing the winner.
        scores[:,0]+=0.35
        return [[options[i] for i in order] for order in scores.argsort(-1,descending=True).tolist()]

def examples(mode,topic,seed,number):
    pool=[r for r in EXAMPLES if r[0]==mode and r[1]!=topic and r[2]!=seed]
    random.Random(number).shuffle(pool)
    pool.sort(key=lambda r:len(set(r[1])&set(topic)),reverse=True)
    return "".join(prompt(m,t,w)+k+"｜"+b+"\n\n" for m,t,w,k,b in [pool[-1],pool[0]])

def parse(raw,seed):
    line=raw.strip().split("\n",1)[0].strip(" 。")
    pair=re.split(r"[｜|]",line,maxsplit=1)
    if len(pair)!=2 or not 0<len(pair[0].strip())<=16 or not 1<len(pair[1].strip())<=80:
        return {"word":seed,"source":seed}
    return {"word":pair[0].strip(),"bridge":pair[1].strip(),"source":seed}

def rank_pool(lm,tok,pool,question,rank):
    if not rank or len(pool)<2:
        return pool, "off" if not rank else "single"
    head=ChoiceHead(lm,tok)
    if len(pool)<=5:
        return head.rank([question],pool)[0],"choice-head"
    # Rotate positions within balanced groups, then compare their winners.
    count=(len(pool)+3)//4
    groups=[head.rank([question],pool[i::count])[0] for i in range(count)]
    winners=head.rank([question],[g[0] for g in groups])[0]
    groups.sort(key=lambda group:winners.index(group[0]))
    return [g[i] for i in range(4) for g in groups if i<len(g)],"grouped-choice-head"


@torch.inference_mode()
def infer(lm,tok,mode,topic,seed,n=3,style="",avoid="",strength=0.65,words=None,rank=True,
          rank_min=1,rank_max=None,sampling="weighted",temperature=1.0,randomness=0.0,
          sampling_scope="cue",top_p=1.0):
    """Local request. Cues and generated text have separate random streams."""
    start=time.perf_counter()
    topic=clean(topic)
    if not topic or mode not in ("idea","image","coding2video") or type(n) is not int or not 1<=n<=12:
        raise ValueError("Invalid topic, medium or batch")
    policy=SamplingPolicy(rank_min=rank_min,rank_max=rank_max,sampling=sampling,temperature=temperature,
                          randomness=randomness,sampling_scope=sampling_scope,top_p=top_p)
    if sampling_scope in ("all","output"):
        if strength not in (0,.65):
            raise ValueError("Explicit output sampling uses unmodified logits")
        strength=0
    trace={"template":VERSION,"fallbacks":[],"cue_source":"manual" if words is not None else "model"}
    stats={"policy":policy.as_dict(),"stages":{}}
    cue_sampling=None
    if words is None:
        words,cue_sampling,attempts=propose(lm,tok,n,seed,policy,topic+" "+style,forbidden(avoid))
        trace["cue_attempts"]=attempts
        stats["stages"]["cue"]={k:cue_sampling[k] for k in ("method","tokens","non_top1")}
    elif (not isinstance(words,list) or len(words)!=n or not all(isinstance(w,str) and w.strip() for w in words)):
        raise ValueError("Expected one cue per request item")
    elif policy!=SamplingPolicy() and sampling_scope in ("cue","cue_start"):
        raise ValueError("Manual cues skip cue sampling")
    def lines(seq,stage,budget,offset):
        return [line for i in range(0,len(seq),4)
                for line in decode_lines(lm,tok,seq[i:i+4],seed+offset+i,policy,stage,stats,trace,budget)]
    def finish(**result):
        stats["tokens"]=sum(s["tokens"] for s in stats["stages"].values())
        count=len(words) if mode=="idea" else sum(bool(a) for a in result["attributes"])
        trace.update(generated_count=count,elapsed=round(time.perf_counter()-start,4))
        return dict(result,words=words,trace=trace,routing=stats,cue_sampling=cue_sampling,generated_count=count)
    if mode=="idea":
        # Keep the same task boundary as SFT and prepend two demonstrations for both arms.
        seq=[examples(mode,topic,w,seed+i)+make_prompt("idea",topic,cue=w,style=style,avoid=avoid)
             for i,w in enumerate(words)]
        shifts=[]
        raw=[]
        exemplars=[r for r in EXAMPLES if r[0]==mode and r[1]!=topic]
        for i in range(0,len(seq),4):
            memories=[]
            def mem(width):
                memories.append(WordMemory(lm,tok,exemplars,topic,words[i:i+4],width,strength))
                return memories[-1]
            raw+=decode_lines(lm,tok,seq[i:i+4],seed+i,policy,"idea",stats,trace,52,mem if strength else None)
            if memories:
                shifts+=memories[0].movements
        trace.update(raw=raw,demonstrations=2)
        items=[]
        for i,(s,w) in enumerate(zip(raw,words)):
            row=parse(s,w)
            bridge=row.get("bridge","").strip("：: ")
            if not bridge or "具体用法" in bridge or re.search(r"[｜|]",bridge):
                row={"word":w,"source":w}
                trace["fallbacks"].append({"stage":"idea","index":i,"to":"cue"})
            items.append(row)
        return finish(items=items,styles=[],
                      memory=dict(strength=strength,examples=len(exemplars),first_choice_changed=sum(shifts)))
    blocked=[w for w in words if w not in topic+style]
    seq=[make_prompt("attribute",topic,cue=w,medium=mode,style=style,avoid=avoid) for w in words]
    trace["attribute_raw"]=lines(seq,"attribute",26,251)
    def property_text(s):
        return "，".join(tidy(s.strip().split("\n")[0],avoid,blocked)[:2])
    props=[property_text(s) for s in trace["attribute_raw"]]
    retry=[i for i,p in enumerate(props) if not p]
    if retry:
        seq=[f"场景：{context(topic,style,avoid)}\n引子：{clean(words[i],60)}\n"
             "只提取一种可用于上述场景的简短视觉特征，省略物件名称。\n可迁移的特征是：" for i in retry]
        again=lines(seq,"attribute",26,357)
        trace["attribute_retries"]=[dict(index=i,raw=s) for i,s in zip(retry,again)]
        for i,s in zip(retry,again):
            props[i]=property_text(s)
    active=[i for i,p in enumerate(props) if p]
    trace["skipped_attributes"]=[i for i,p in enumerate(props) if not p]
    seq=[make_prompt(mode,topic,attribute=props[i],style=style,avoid=avoid) for i in active]
    raw=[""]*len(words)
    for i,line in zip(active,lines(seq,"visual",64,509)):
        raw[i]=line
    clean_lines=[tidy(s.strip().split("\n")[0],avoid,blocked) for s in raw]
    pool=list(dict.fromkeys("，".join(tags) for tags in clean_lines if len(tags)>=4))
    ranked,strategy=rank_pool(lm,tok,pool,"选出最契合主题且技法协调的画风词："+topic+" "+style,rank)
    trace.update(raw=raw,cleaned=clean_lines,before_rank=pool,after_rank=ranked,rank_strategy=strategy)
    return finish(candidates=ranked,attributes=props,rank_strategy=strategy)


def attach(lm, adapter):
    from peft import PeftModel
    model = PeftModel.from_pretrained(
        lm, str(adapter), local_files_only=True, is_trainable=False
    ).eval()
    lm = model.get_base_model()
    tensors = [p for name, p in lm.named_parameters() if "lora_" in name]
    if len(tensors) != 84 or sum(p.numel() for p in tensors) != 4_538_368:
        raise RuntimeError("Expected the 42 Clinamen v1 LoRA branches")
    lm.clinamen_version = VERSION
    return lm.eval()


def load(base,device,adapter=None):
    if not Path(base).is_dir():
        raise FileNotFoundError("Set the local Qwen3.5-9B-Base path")
    if adapter:
        from .paths import verify_adapter
        verify_adapter(Path(adapter))
    tok=AutoTokenizer.from_pretrained(base,local_files_only=True,trust_remote_code=False,padding_side="left")
    import os
    import transformers.modeling_utils as mu
    reader = mu.safe_open
    def local_reader(*a, **kw):
        if kw.get("backend") == "mmap" and kw.get("device") == "cpu":
            kw["backend"] = "pread"
        return reader(*a, **kw)
    try:
        if os.name == "nt":
            mu.safe_open = local_reader
        lm,info=Qwen3_5ForCausalLM.from_pretrained(base,local_files_only=True,
            device_map={"":device},dtype=torch.bfloat16,use_safetensors=True,output_loading_info=True)
    finally:
        mu.safe_open = reader
    if any(info.get(k) for k in ("missing_keys","mismatched_keys","error_msgs")):
        raise RuntimeError(str(info)[:400])
    if lm.config.hidden_size!=4096 or len(lm.model.layers)!=32:
        raise ValueError("Expected Qwen3.5-9B-Base")
    if adapter:
        lm=attach(lm,adapter)
    return lm.eval(),tok

if __name__=="__main__":
    import sys
    a=argparse.ArgumentParser()
    a.add_argument("--base",required=True)
    a.add_argument("--device",default="cuda:0")
    a.add_argument("--adapter")
    args=a.parse_args()
    requests=json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    model,tokenizer=load(args.base,args.device,args.adapter)
    for request in requests:
        result=infer(model,tokenizer,**request)
        print(json.dumps(result,ensure_ascii=True),flush=True)
