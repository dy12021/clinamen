"""Train-only subspaces reduce the number of trainable coefficients on the vision merger."""
import math
import torch
import torch.nn.functional as F
from torch import nn
from safetensors.torch import load_file

class ReducedEye(nn.Module):
    def __init__(self,d,k,drop):
        super().__init__()
        self.register_buffer('mu_x',torch.empty(4608))
        self.register_buffer('mu_y',torch.empty(4096))
        self.register_buffer('u',torch.empty(4608,d))
        self.register_buffer('w',torch.empty(4096,d))
        self.register_buffer('sy',torch.empty(d))
        self.a=nn.Linear(d,k,bias=False)
        self.b=nn.Linear(k,d,bias=False)
        self.final=nn.Linear(d,1,bias=False)
        nn.init.zeros_(self.b.weight)
        nn.init.normal_(self.final.weight,std=.01)
        self.drop=nn.Dropout(drop)
    def features(self,x,y):
        return (x-self.mu_x)@self.u, ((y-self.mu_y)@self.w)/self.sy
    def reduced(self,x,y):
        residual=self.b(self.a(self.drop(x)))
        z=F.layer_norm(y+residual,(y.size(-1),))
        return self.final(self.drop(z)).squeeze(-1)
    def forward(self,x,merged):
        return self.reduced(*self.features(x,merged))
    @torch.no_grad()
    def factors(self):
        # fc2(low-rank + bias) then project. Batch and spatial averaging commute.
        left=self.u@self.a.weight.T
        right=(self.b.weight.T*self.sy)@self.w.T
        offset=-(self.mu_x@left)@right
        return left,right,offset


def pack(f):
    return {k:f[k].float() for k in ('merged','texture')}|{'x':f['h'].float().mean(1)}
class Eye(nn.Module):
    def __init__(self,rank=8):
        super().__init__()
        self.a=nn.Linear(4608,rank,bias=False)
        self.b=nn.Linear(rank,4096,bias=False)
        nn.init.zeros_(self.b.weight)
        self.readout=nn.Linear(4096,1,bias=False)
        nn.init.normal_(self.readout.weight,std=.001)
        self.rank=rank
    def forward(self,x,merged):
        # Mean-pooling commutes exactly with the merger's last projection and LoRA.
        delta=self.b(self.a(x))*2
        return self.readout(F.layer_norm(merged+delta,(4096,))).squeeze(-1)
def feat_look(data,stats):
    # Centering is fit on training clips only. Independent of the quality score.
    t=F.normalize(data['texture']-stats['t'],dim=-1)
    g=F.normalize(data['merged']-stats['g'],dim=-1)
    return torch.cat((t*math.sqrt(.8),g*math.sqrt(.2)),dim=-1)
