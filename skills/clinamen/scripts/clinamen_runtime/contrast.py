"""Only sampled cues enter the design pass. No demonstrations, style catalog or domain priors."""
from .c2v_prompt import clean
from .c2v_spec import encode_answer
VERSION='clinamen-structure-01'
SOURCES=('c2v_prompt.py','c2v_spec.py')
def make_prompt(task,cue,other='',avoid='',**_):
    assert task=='design' and cue
    sep=f'同批另一来源是「{clean(other,60)}」。两者最容易混淆的特征不能作为本稿的主要依据。只写前者，别混合。' if other else ''
    ban='避开'+clean(avoid,100)+'。' if avoid else ''
    msg=(f'只取「{clean(cue,60)}」特有的内部构造或受力方式，转成能画在任意主体上的代码动画画法。'+sep+
    '先想象去掉颜色、字和装饰后，远看剪影和内部留白如何组织。规律写出构形关系，什么变了，哪里随之怎样重排，'
    '能从变化反推出来源。颜色服从构形。不要写来源名称、专属部件、故事或解释。'+ban+
    '只写一行，格式为：技法=画法短名｜配色=颜色分给哪些面｜规律=结构和变化过程')
    return '<|im_start|>user\n'+msg+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
def encode(row,tokenizer):return encode_answer(row,tokenizer,make_prompt(**row))
def jobs(cues,avoid=''):
    # Stable adjacent pairs in the draw, no curated negative vocabulary.
    return [dict(task='design',cue=c,other=cues[(i^1)%len(cues)] if len(cues)>1 else '',avoid=avoid) for i,c in enumerate(cues)]
