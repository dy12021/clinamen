"""Live creative decoding. Explicit policies replace all other samplers and biases."""
import torch
from .open_vocab import VocabularySampler


class DrawNext:
    """Sample once from raw model logits and let generate handle caching and stopping."""
    def __init__(self, sampler):
        self.sampler = sampler
        self.steps = []

    def __call__(self, input_ids, scores):
        choices = [self.sampler.choose(row) for row in scores]
        self.steps.append(choices)
        selected = torch.tensor([item["id"] for item in choices], device=scores.device)
        return torch.full_like(scores, -torch.inf).scatter_(1, selected[:, None], 0.)

    def audit(self, ids, tok):
        sequences = []
        for row, tokens in enumerate(ids.tolist()):
            steps = []
            for col, token in enumerate(tokens):
                step = self.steps[col][row]
                if token != step["id"]:
                    if token == tok.pad_token_id:
                        break
                    raise RuntimeError("Unexpected modification after sampling")
                steps.append(step)
                if token == tok.eos_token_id or "\n" in tok.decode([token]):
                    break
            sequences.append(steps)
        return sequences


def decode_lines(lm,tok,seq,seed,policy,stage,stats,trace,budget,memory=None):
    inputs = tok(seq,return_tensors="pt",add_special_tokens=False,padding=True).to(lm.device)
    width = inputs.input_ids.shape[1]
    opts = dict(max_new_tokens=budget,stop_strings=["\n"],tokenizer=tok,pad_token_id=tok.pad_token_id)
    part = stats.setdefault("stages",{}).setdefault(stage,dict(tokens=0))
    torch.manual_seed(seed % (1<<62))
    if policy.sampling_scope in ("all","output"):
        # The sampler gets the unmodified 9B predictions before any top-k, top-p or memory tilt.
        sampler = VocabularySampler(tok,lm.lm_head.weight.shape[0],lm.device,policy,seed)
        draw = DrawNext(sampler)
        result = lm.generate(**inputs,**opts,do_sample=False,logits_processor=[draw])
        ids = result[:,width:]
        batches = draw.audit(ids,tok)
        trace.setdefault("output_steps",{}).setdefault(stage,[]).extend(batches)
        ranks = [step["rank"] for steps in batches for step in steps]
        part.update(method="agent",min_rank=min(min(ranks),part.get("min_rank",float("inf"))),
                    max_rank=max(ranks+[part.get("max_rank",0)]))
        part["tokens"] += len(ranks)
    else:
        params = (dict(temperature=.76,top_p=.91,top_k=40) if stage=="idea"
                  else dict(temperature=.86,top_p=.94,top_k=48))
        processors = [memory(width)] if memory is not None else []
        result = lm.generate(**inputs,**opts,do_sample=True,logits_processor=processors,**params)
        ids = result[:,width:]
        part.update(method="standard",**params)
        for tokens in ids.tolist():
            for token in tokens:
                part["tokens"] += 1
                if token==tok.eos_token_id or "\n" in tok.decode([token]):
                    break
    return tok.batch_decode(ids,skip_special_tokens=True)
