"""Rank-controlled generation of independent cues from the tokenizer vocabulary."""
from .sampling import SamplingPolicy, distribution, ordinal
import re
import unicodedata
import torch

# No topic, examples, candidate nouns or domain selectors in this prefix.
PREFIX = "以下是随机抽取的一组具体事物的中文名称，每一项都与上一项无关。每行只写一个名词。\n1. "
STOP = re.compile(r"[\r\n，,、。；;：:！!？?（）()【】\[\]｜|]")
MAX_TOKENS = 12
MAX_ROUNDS = 5


def text_ids(tok, width):
    """Never decode undefined projection rows or multimodal/control symbols as text."""
    special = set(tok.all_special_ids)
    special.update(i for i, t in tok.added_tokens_decoder.items() if t.special)
    defined = set(tok.get_vocab().values())
    if not defined or min(defined)<0 or max(defined)>=width:
        raise ValueError("Tokenizer and output vocabulary do not match")
    valid = sorted(defined - special - {tok.eos_token_id, tok.pad_token_id})
    if not valid:
        raise ValueError("No text token available")
    return valid, len(defined)


def normalize(raw, topic, excluded, seen):
    """Check complete text only. Byte pieces and non-Chinese words can all participate."""
    word = unicodedata.normalize("NFC", STOP.split(raw,1)[0]).strip(" \t“”‘’\"'《》「」.")
    key = unicodedata.normalize("NFKC", word).casefold()
    if not 1<=len(word)<=10 or not word.isprintable() or "\ufffd" in word:
        return "", "invalid_text"
    if any(c.isdigit() for c in word) or not any(c.isalpha() for c in word) or any(not (c.isalnum() or c in " -·'’" or
            unicodedata.category(c).startswith("M")) for c in word):
        return "", "not_a_word"
    if key in seen:
        return "", "duplicate"
    if key in topic or any(x in key for x in excluded):
        return "", "topic_or_exclusion"
    return word, None


class VocabularySampler:
    """Select only from the requested ranks. Never silently relax a failed window."""
    def __init__(self, tok, width, device, policy, seed):
        if tok.eos_token_id is None:
            raise ValueError("Cue generation requires EOS")
        valid, self.defined = text_ids(tok,width)
        self.width = width
        self.text_size = len(valid)
        self.start_ids = torch.tensor(valid,device=device)
        self.ids = torch.tensor(sorted(valid+[tok.eos_token_id]),device=device)
        self.policy = policy
        self.policy.bounds(len(valid))
        self.continuation = SamplingPolicy() if self.policy.sampling_scope == "cue_start" else self.policy
        self.generator = torch.Generator(device=device).manual_seed((seed ^ 0xCE03) % (1<<63))

    def choose(self, logits, first=False):
        ids = self.start_ids if first else self.ids
        scores = logits.index_select(0,ids).float()
        policy = self.policy if first else self.continuation
        indices, probs = distribution(scores, policy)
        if policy.uniform_weight == 1:
            slot = int(torch.randint(len(indices), (), generator=self.generator, device=indices.device))
        else:
            slot = int(torch.multinomial(probs,1,generator=self.generator)[0])
        index = int(indices[slot])
        rank = policy.rank_min + slot if policy.top_p<1 or len(indices)<len(ids) else ordinal(scores, index)
        return dict(id=int(ids[index]), rank=rank, support=len(indices),
                    probability=float(probs[slot]), non_top1=rank!=1)


@torch.inference_mode()
def propose(lm,tok,n,seed,policy=SamplingPolicy(),topic="",avoid=()):
    """Draw word beginnings, autoregressively complete them and retry rejected strings."""
    if type(n) is not int or not 1<=n<=12:
        raise ValueError("Expected 1..12 cues")
    device = lm.lm_head.weight.device
    cue_policy = SamplingPolicy() if policy.sampling_scope == "output" else policy
    sampler = VocabularySampler(tok,lm.lm_head.weight.shape[0],device,cue_policy,seed)
    prefix = tok.encode(PREFIX,add_special_tokens=False,return_tensors="pt").to(device)
    context = unicodedata.normalize("NFKC",topic).casefold()
    excluded = [unicodedata.normalize("NFKC",x).casefold() for x in avoid if x]
    words, seen, attempts = [], set(), []
    totals = dict(tokens=0,non_top1=0)
    for trial in range(MAX_ROUNDS):
        if len(words)>=n:
            break
        remaining = n-len(words)
        for offset in range(0,remaining,4):
            batch=min(4,remaining-offset)
            ids=prefix.repeat(batch,1)
            sequences=[[] for _ in range(batch)]
            steps=[[] for _ in range(batch)]
            finished=[False]*batch
            state=None
            for pos in range(MAX_TOKENS):
                result=lm(input_ids=ids, past_key_values=state, logits_to_keep=1, use_cache=True)
                state=result.past_key_values
                if state is None:
                    raise RuntimeError("No model cache for autoregressive cue decoding")
                next_ids=[]
                for i in range(batch):
                    if finished[i]:
                        next_ids.append(tok.eos_token_id)
                        continue
                    step=sampler.choose(result.logits[i,-1],first=pos==0)
                    token=step["id"]
                    next_ids.append(token)
                    steps[i].append(step)
                    totals["tokens"]+=1
                    totals["non_top1"]+=int(step["non_top1"])
                    if token==tok.eos_token_id:
                        finished[i]=True
                    else:
                        sequences[i].append(token)
                        finished[i]=bool(STOP.search(tok.decode(sequences[i])))
                if all(finished):
                    break
                ids=torch.tensor(next_ids,device=device)[:,None]
            del result,state
            for i,sequence in enumerate(sequences):
                raw=tok.decode(sequence)
                word,reason=normalize(raw,context,excluded,seen) if finished[i] else ("","unfinished")
                attempts.append(dict(round=trial+1,raw=raw,word=word,rejected=reason,steps=steps[i]))
                if word:
                    words.append(word)
                    seen.add(unicodedata.normalize("NFKC",word).casefold())
    if not words:
        raise RuntimeError("Model produced no usable cue within the retry budget; change seed or exclusions")
    full = sampler.policy.rank_min==1 and sampler.policy.rank_max is None
    method = ("top-p" if full else "rank-window+top-p") if sampler.policy.top_p<1 else (
        "full-vocabulary" if full else "rank-window")
    info=dict(method=method, **sampler.policy.as_dict(), uniform_weight=sampler.policy.uniform_weight,
              first_support=[a["steps"][0]["support"] for a in attempts if a["word"]],
              first_ranks=[a["steps"][0]["rank"] for a in attempts if a["word"]],
              text_tokens=sampler.text_size,tokenizer_ids=sampler.defined,projection_rows=sampler.width,
              requested=n,accepted=len(words),attempts=len(attempts),rejections=len(attempts)-len(words),
              **totals)
    return words,info,attempts
