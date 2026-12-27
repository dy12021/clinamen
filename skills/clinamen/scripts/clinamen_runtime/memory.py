"""A closed-form, per-medium association head on the frozen token embeddings."""
import torch
from torch.nn.functional import normalize

class WordMemory:
    """Map (brief, cue) to a keyword vector, affecting only the first token.

    Solve a small ridge regression in the dual. Keep the decoder's top words
    and tilt them softly, never whitelist training words or edit the base.
    """
    @torch.no_grad()
    def __init__(self, lm, tok, rows, topic, cues, prefix, strength=0.65):
        self.prefix = prefix
        self.strength = strength
        self.embed = lm.get_input_embeddings()
        self.tokenizer_size = self.embed.weight.size(0)
        def pool(texts):
            ids = tok(texts, return_tensors="pt",padding=True,add_special_tokens=False)
            vectors = self.embed(ids.input_ids.to(lm.device)).float()
            mask = ids.attention_mask.to(lm.device).unsqueeze(-1)
            return normalize((vectors*mask).sum(dim=1))
        n=len(rows)
        tasks=pool([r[1] for r in rows]+[topic]*len(cues))
        seeds=pool([r[2] for r in rows]+cues)
        features=torch.cat([tasks,seeds],dim=-1).cpu()
        features=features-features[:n].mean(0,keepdim=True)
        x=features[:n]
        y=pool([r[3] for r in rows]).cpu()
        y=y-y.mean(0,keepdim=True)
        gram=x@x.T+torch.eye(n)*0.8
        # Solve only the small dual system, never construct a large dense map.
        mixing=torch.linalg.solve(gram,x@features[n:].T).T
        self.target=normalize(mixing@y).to(lm.device)
        self.first=[tok.encode(s,add_special_tokens=False)[0] for s in cues]
        self.movements=[]

    def __call__(self,input_ids,scores):
        if input_ids.shape[1]!=self.prefix or self.strength==0:
            return scores
        values,ids=scores.topk(96,dim=1)
        vectors=normalize(self.embed(ids.clamp_max(self.tokenizer_size-1)).float(),dim=-1)
        sim=(vectors*self.target[:,None]).sum(-1)
        z=(sim-sim.mean(-1,keepdim=True))/sim.std(-1,keepdim=True).clamp_min(1e-5)
        adjusted=values+self.strength*z.clamp(-1.5,1.5)
        # Keep open-ended associations while disfavoring verbatim seed copying.
        adjusted-=1.8*(ids==torch.tensor(self.first,device=ids.device)[:,None])
        self.movements=(adjusted.argmax(-1)!=0).tolist()
        return scores.scatter(1,ids,adjusted.to(scores.dtype))
