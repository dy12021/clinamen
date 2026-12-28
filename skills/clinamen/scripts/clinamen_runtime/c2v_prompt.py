"""Shared prompt boundaries for Clinamen Code2Video. No style examples, topic banks or media lists."""
import re
VERSION='clinamen-code2video-2'
def clean(text,n=220):
    s=" ".join(text.replace("<|","").replace("|>","").split())
    if len(s)>n:raise ValueError(f'输入超过 {n} 个字符，请拆成多个镜头。')
    return s
def make_prompt(task,topic='',cue='',style='',avoid='',next_scene='',**kw):
    no=('避开：'+clean(avoid,100)+'\n') if avoid else ''
    if task=='design' and cue:
        return ('从引子借一种形色关系，设计可以跨场景复用的代码动画画风。不要画出引子本身。只答一行：绘制技法｜颜色分配｜可变化的视觉规律。\n'
                f'引子：{clean(cue,60)}\n{no}画风：')
    if task=='apply' and topic and style:
        end=('接到：'+clean(next_scene)+'\n') if next_scene else ''
        return ('将画风落实到场景中已有主体。用动作控制可绘制的变化，结尾用其中一个形状接到下个画面，没给下个画面就自然收住。只答一行：部位画法｜动作与画法联动｜画面收束。\n'
                f'画风：{clean(style,200)}\n场景：{clean(topic)}\n{end}{no}画法：')
    raise ValueError('Invalid code2video example or request')
def encode(row,tokenizer):
    x=tokenizer.encode(make_prompt(**row),add_special_tokens=False)
    txt=row['target']
    if txt.count('｜')!=2 or re.search(r'[\r\n]|<\|',txt):
        raise ValueError(row['id'])
    y=tokenizer.encode(txt,add_special_tokens=False)
    if tokenizer.decode(y)!=txt:raise ValueError(row['id'])
    return x+y,[-100]*(len(x)-1)+y+[tokenizer.eos_token_id]
