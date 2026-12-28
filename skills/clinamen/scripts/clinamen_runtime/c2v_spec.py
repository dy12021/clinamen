"""Code2Video: labelled answers and separate extraction/application. No few-shot style anchors."""
import re
from .c2v_prompt import clean
VERSION='clinamen-code2video-2b'
def make_prompt(task,topic='',cue='',style='',avoid='',next_scene='',**unused):
    no=('避开：'+clean(avoid,100)+'\n') if avoid else ''
    if task=='design' and cue:
        return ('代码动画的画风提案。只从灵感提取一条形状、质地或运动规律，不出现原物和它的零件。'
                '设计一种可迁移到其他题材的具体画法，给出颜色如何分配、动态时图形怎样改变。'
                '按此格式只写一行，三项必须完整：技法=短名称｜配色=具体分配｜规律=条件与可见变化。\n'
                f'灵感：{clean(cue,60)}\n{no}画风提案：\n')
    if task=='apply' and topic and style:
        if next_scene:
            end='让一个局部图形变成下个画面中指定的形状，写清变形过程和目标名称。'
            nxt='下个画面：'+clean(next_scene)+'\n'
        else:
            end='只写动作结束后画面内的余势或停留形态，不切换场景。'
            nxt=''
        return ('给代码动画作者写三条能画出来的指示。只处理已有主体，保留指定画风。'
                '第一条把颜色与技法用在具体部位，第二条说明题中动作怎样改变这一画法，第三条'+end+
                '按此格式只写一行：造型=部位和画法｜联动=动作与具体变化｜收尾=最后的形态。\n'
                f'指定画风：{clean(style,200)}\n场景：{clean(topic)}\n{nxt}{no}绘制指示：\n')
    raise ValueError('Invalid code2video record')
def encode_answer(row,tokenizer,prompt):
    x=tokenizer.encode(prompt,add_special_tokens=False)
    txt=row['target']
    y=tokenizer.encode(txt,add_special_tokens=False)
    if txt.count('｜')!=2 or re.search(r'[\r\n]|<\|',txt) or tokenizer.decode(y)!=txt:
        raise ValueError(row['id'])
    return x+y,[-100]*(len(x)-1)+y+[tokenizer.eos_token_id]
def encode(row,tokenizer):
    return encode_answer(row,tokenizer,make_prompt(**row))
