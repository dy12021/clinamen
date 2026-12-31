"""Read only Qwen3.5's local visual tower. Inputs are actual sRGB decoded frames, no text."""
from .paths import model_dir
from .c2v_paths import CHECKS
from pathlib import Path
import json
base=model_dir('judge')
def read(p):
    return json.loads(Path(p).read_text('utf-8-sig'))
from .local_only import offline
offline()
import torch,numpy as np
from safetensors import safe_open
from safetensors.torch import save_file,load_file
from torch import nn
import torch.nn.functional as F
def prepare(rgb,device):
    # 2 identical temporal samples for each still, 16px patches in 2x2 merge order.
    assert rgb.dtype==torch.uint8 and rgb.ndim==4 and rgb.shape[1:]==(224,384,3)
    x=rgb.to(device=device,dtype=torch.float32)/127.5-1
    x=x.reshape(-1,7,2,16,12,2,16,3).permute(0,1,4,2,5,7,3,6)
    return x.unsqueeze(6).expand(-1,-1,-1,-1,-1,-1,2,-1,-1).reshape(-1,1536)
class Encoder:
    def __init__(self,device):
        from transformers.models.qwen3_5.modeling_qwen3_5 import Qwen3_5VisionModel
        from transformers.models.qwen3_5.configuration_qwen3_5 import Qwen3_5VisionConfig
        self.device=device
        cfg=Qwen3_5VisionConfig(**read(base/'config.json')['vision_config'])
        cfg._attn_implementation='sdpa'
        spec=read(base/'model.safetensors.index.json')['weight_map']
        keys={k:v for k,v in spec.items() if k.startswith('model.visual.')}
        with torch.device('meta'):net=Qwen3_5VisionModel(cfg)
        # Materialize nonpersistent buffers, including rotary frequencies.
        net=net.to_empty(device='cpu')
        from transformers.models.qwen3_5.modeling_qwen3_5 import Qwen3_5VisionRotaryEmbedding
        net.rotary_pos_emb=Qwen3_5VisionRotaryEmbedding((cfg.hidden_size//cfg.num_heads)//2)
        state={}
        for f in set(keys.values()):
            if f not in CHECKS['judge']['files'] or (base/f).stat().st_size!=CHECKS['judge']['files'][f][0]:
                raise ValueError('Unexpected vision shard')
            with safe_open(base/f,framework='pt',device='cpu') as src:
                for name,file in keys.items():
                    if f==file:state[name.removeprefix('model.visual.')]=src.get_tensor(name)
        net.load_state_dict(state,strict=True,assign=True)
        self.dtype=torch.float32 if str(device)=='cpu' else torch.bfloat16
        self.net=net.requires_grad_(False).eval().to(device=device,dtype=self.dtype)
        self.net.rotary_pos_emb=Qwen3_5VisionRotaryEmbedding((cfg.hidden_size//cfg.num_heads)//2).to(device)

        assert len(keys)>300 and not any(b.is_meta for b in net.buffers())
        print('vision',len(keys),'tensors',sum(p.numel() for p in net.parameters()),device,flush=True)
    @torch.inference_mode()
    def encode(self,rgb):
        net=self.net; n=len(rgb)
        grid=torch.tensor([[1,14,24]]*n,device=self.device,dtype=torch.long)
        x=prepare(rgb,self.device)
        data={}
        def before(mod,args):data['h']=args[0].reshape(n,84,-1)
        def mid(mod,args,y):
            z=F.layer_norm(y.float(),(1152,)).view(n,336,-1)
            data['texture']=torch.cat([z.mean(1),z.std(1)],dim=-1)
        a=net.merger.linear_fc2.register_forward_pre_hook(before)
        b=net.blocks[12].register_forward_hook(mid)
        try:y=net(x.to(self.dtype),grid).pooler_output.view(n,84,-1)
        finally:a.remove();b.remove()
        assert torch.isfinite(y).all() and data['h'].shape==(n,84,4608)
        # Preserve pre-projection tokens to train LoRA inside the real merger.
        data['merged']=y.float().mean(1)
        return {k:v.contiguous().cpu() for k,v in data.items()}
