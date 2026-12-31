"""A whole-shot plan. Keep independent from design, apply and bind adapters."""
import re
from .c2v_prompt import clean
VERSION='clinamen-frame-1'
SOURCES=('c2v_prompt.py',)
LABELS=('构图','造型','色层','动势','实现')
NAMES=('layout','shape','color','motion','implementation')

def brief(task,topic='',style='',avoid='',**_):
    if task!='direct' or not topic or not style:
        raise ValueError('direct requires an action and a visual rule')
    ban=('避开「'+clean(avoid,100)+'」。') if avoid else ''
    return (f'文案「{clean(topic)}」。画法「{clean(style,200)}」。'+ban+
            '为代码动画设计整幅画面。保留主体、动作和指定用色，不增物件。让画法同时决定主体轮廓、环境大形和动作过程。'
            '给出可执行的几何与分层方法。只回一行中文，每项约30字，格式为：'
            '构图=机位占幅路径与留白｜造型=主体和背景共用的形状规律｜色层=大底主体与强调色的面积或明度｜动势=动作如何带动整片形色｜实现=算法与参数')

def make_prompt(**row):
    return '<|im_start|>user\n'+brief(**row)+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'

def parse(raw):
    parts=raw.strip().split('｜')
    if len(parts)!=len(NAMES):raise ValueError('five fields required')
    obj={}
    for name,label,part in zip(NAMES,LABELS,parts):
        key,sep,value=part.strip().partition('=')
        value=value.strip()
        if key!=label or not sep or not 6<=len(value)<=96 or re.search(r'[\x00-\x1f|<>\x60]|(?:构图|造型|色层|动势|实现)=',value):
            raise ValueError('invalid field '+label)
        obj[name]=value
    return obj

def encode(row,tokenizer):
    prompt=make_prompt(**row)
    canonical=tokenizer.apply_chat_template([dict(role='user',content=brief(**row))],
                                          tokenize=False,add_generation_prompt=True,enable_thinking=False)
    if canonical!=prompt:raise ValueError('Incompatible chat template')
    x=tokenizer.encode(prompt,add_special_tokens=False)
    txt=row['target']
    parse(txt)
    y=tokenizer.encode(txt,add_special_tokens=False)
    if tokenizer.decode(y)!=txt:raise ValueError(row['id'])
    return x+y,[-100]*(len(x)-1)+y+[tokenizer.eos_token_id]
