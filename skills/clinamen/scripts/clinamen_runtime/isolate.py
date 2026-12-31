"""Open-vocabulary cue to an abstract sensory description, then a separate blind design pass."""
from .c2v_prompt import clean
from .c2v_spec import encode_answer
VERSION='clinamen-impression-02'
SOURCES=('c2v_prompt.py','c2v_spec.py')
def make_prompt(task,cue='',impression='',avoid='',**_):
    ban=('排除：'+clean(avoid,100)+'。') if avoid else ''
    if task=='feel' and cue and not impression:
        text=(f'只在心里联想「{clean(cue,60)}」，闭上眼睛，把印象译为不带物象的绘画手感。'
              '用形容词和动作短语描述表面质地、力度的快慢变化、光与色的分布。不要描摹外形。'
              '禁止写出事物名、任何专属器官、部件、场景、比喻或拟声词。每项约十字。'+ban+
              '只答一行：触感=质地｜节奏=力度及时间变化｜光色=色调与明暗')
    elif task=='design' and impression and not cue:
        text=(f'创作一种可同时用在任意文字、风景和界面上的绘画技法。只看这份抽象感受：{clean(impression,165)}。'
              '将质地化为笔触与负形，将节奏化为运动时的用笔规律，将光色分配给具体的亮暗面。'
              '保留主体原有剪影。只改变画法，不能猜来源、添加物件、专属部件或故事。'
              '写清什么条件使笔触、边缘或色层如何变化。'+ban+'只答一行：技法=画法短名｜配色=色面分配｜规律=驱动量和可见变化')
    else:raise ValueError('The second pass never sees the source or topic')
    return '<|im_start|>user\n'+text+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
def encode(row,tokenizer):return encode_answer(row,tokenizer,make_prompt(**row))
