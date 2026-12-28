"""Code2Video, action-conditioned art direction. No prescribed style, domain or palette."""
from . import c2v_spec
from .c2v_prompt import clean
VERSION='clinamen-code2video-2d'
SOURCES=('c2v_prompt.py','c2v_spec.py')

def brief(task,topic='',cue='',style='',avoid='',next_scene='',**_):
    ban=('全程避开：'+clean(avoid,100)+'\n') if avoid else ''
    if task=='design' and cue:
        return (f'灵感来源「{clean(cue,60)}」只供抽象。借它的一种形色或物理特征，为任意主体发明可复用的代码动画画法。'
                '回答不提来源的名字、零件、情节或专属动作。要让任意轮廓都能按此规律绘制。颜色分给具体部位，'
                '规律写清什么条件使哪些可见细节怎样改变。不指定故事，不堆特效。\n'+ban+
                '只回一行中文，三项完整，约50字，格式为：技法=具体画法的短名称｜配色=颜色怎么分配｜规律=条件和视觉变化')
    if task=='apply' and topic and style:
        end=('最后把一个已有部位连续变成「'+clean(next_scene)+'」，说明局部怎么变，明确写出目标形状。'
             if next_scene else '结尾只写这个动作完成后的局部状态或余势，不转场。')
        return (f'程序动画场景「{clean(topic)}」。\n指定画风「{clean(style,200)}」。\n'+ban+
                '只在已有主体上作画。保留指定风格最具辨识度的技法和配色，按主体的形状灵活运用。'
                '把场景中特有动作的进度或幅度变成技法的具体变化，写清哪个部位、受什么驱动、怎么变，不能只复述动作和画风。'
                +end+'\n只回一行中文，每项约25字，格式为：造型=局部画法｜联动=动作驱动的可见变化｜收尾=如何结束')
    raise ValueError('Invalid Code2Video stage')

def make_prompt(**row):
    return '<|im_start|>user\n'+brief(**row)+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
def encode(row,tokenizer):
    prompt=make_prompt(**row)
    canonical=tokenizer.apply_chat_template([dict(role='user',content=brief(**row))],
                                          tokenize=False,add_generation_prompt=True,enable_thinking=False)
    assert canonical==prompt
    return c2v_spec.encode_answer(row,tokenizer,prompt)
