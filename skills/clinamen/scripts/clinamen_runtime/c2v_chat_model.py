"""Task-specific adapters for art direction after v1 cue sampling."""
import torch
from . import c2v_frame
from .c2v_model import Engine, PeftModel, load, check_adapter, c2v_chat, c2v_art, c2v_bind, rank_pool

class ArtEngine(Engine):
    """Use instruction weights for the design/application stages only."""
    def __init__(self,base,device,additional):
        self.info={'chat':dict(template=c2v_chat.VERSION)}
        for key,path in additional.items():
            if key=='chat':raise ValueError('Reserved adapter name')
            self.info[key]=check_adapter(base,path,'chat')
            if self.info[key]['template'] not in (c2v_chat.VERSION,c2v_art.VERSION,c2v_bind.VERSION,c2v_frame.VERSION):
                raise ValueError('Expected an instruction adapter')
        if additional:
            # For a fair no-LoRA ablation, the baseline uses the exact prompt of the first adapter.
            self.info['chat']['template']=self.info[next(iter(additional))]['template']
        self.lm,self.tok=load(str(base),device)
        self.net=None
        for key,path in additional.items():
            if self.net is None:
                self.net=PeftModel.from_pretrained(self.lm,str(path),local_files_only=True,adapter_name=key,is_trainable=False)
            else:
                self.net.load_adapter(str(path),adapter_name=key,is_trainable=False,local_files_only=True)
        if self.net is not None:
            self.lm=self.net.get_base_model()
            assert sum('lora_' in n for n,_ in self.lm.named_parameters())==84*len(additional)
        self.active=None
        self.prompt=c2v_chat.make_prompt
        self.use('chat')
    def use(self,name):
        if name not in self.info:raise ValueError('Unknown instruction adapter')
        if name!=self.active and self.net is not None:
            if name=='chat':self.net.base_model.disable_adapter_layers()
            else:
                self.net.base_model.enable_adapter_layers()
                self.net.set_adapter(name)
            self.net.requires_grad_(False).eval()
        self.active=name
    def cues(self,*args,**kwargs):
        raise RuntimeError('Only the independent v1 proposer draws automatic cues')
    @torch.inference_mode()
    def rank(self,topic,options):
        self.use('chat')
        return rank_pool(self.lm,self.tok,options,'给「'+topic+'」选出最贴合主体，且动作对画法有具体影响的动画方案。',True)[0]
