"""Project the chosen direction onto each beat without inventing a style vocabulary."""
import re
from collections import Counter

def segments(s):
    """Language-light review hints. Compare only the current plan, never a fixed list of subjects."""
    return re.findall(r'[\u3400-\u9fff]{2,}|[A-Za-z0-9]{3,}',str(s or '').lower())

def echo(source,focus,elsewhere):
    # Conservative: a shared two-character noun or longer phrase is a question, not a veto.
    possible=set()
    for part in segments(source):
        if part.isascii():
            if part in elsewhere and part not in focus:possible.add(part)
            continue
        for i in range(len(part)-1):
            for j in range(min(i+13,len(part)),i+1,-1):
                s=part[i:j]
                if s in elsewhere and s not in focus:
                    possible.add(s);break
    found=[]
    for part in sorted(possible,key=lambda x:(-len(x),x)):
        if not any(part in prev for prev in found):found.append(part)
    return found[:5]

def build_notes(selected):
    shots=selected['shots']
    scenes=[s['scene'] for s in shots]
    counts=Counter(tuple(c['percent']) for s in shots if isinstance(c:=s.get('control'),dict)
                   and isinstance(c.get('percent'),list) and all(type(x)==int for x in c['percent']))
    steps=[]
    for i,s in enumerate(shots):
        c=s.get('control') or {}
        row={'beat':i+1,'before':scenes[i-1] if i else None,'required_here':scenes[i],
             'following':scenes[i+1] if i+1<len(scenes) else None,'review':[]}
        for name in ('drawing','motion','end'):
            what=echo(s.get(name),scenes[i].lower(),' '.join(scenes[i+1:]).lower())
            if what:
                row['review'].append(dict(field=name,shared_with_later=what,
                    question='这些字也出现在后续镜头。检查是否提前演完后面的事件。交接只需提供下一镜的起点。'))
        if isinstance(c.get('percent'),list) and all(type(x)==int for x in c['percent']) and counts[tuple(c['percent'])]>1:
            row['review'].append(dict(field='control',question='多镜的强度曲线相同。逐镜独立确定实际驱动、量纲和作用部位。'))
        steps.append(row)
    return steps

def source_hints(src):
    """Advisories only. Pixel tests and human/vision review remain decisive."""
    hints=[]
    if 'C.palette' in src:hints.append('画风色值在 f.P，C 是几何工具。')
    if re.search(r'\bf\.(?:width|height)\b',src):hints.append('逻辑画幅在 f.w 和 f.h。')
    if not re.search(r'\bf\.signature\s*\(',src):hints.append('在底形之外用 f.signature(()=>{ ... }) 绘制真实的局部材质。')
    if re.search(r'\bf\.bind\(\s*(?:0|1|0?\.\d+)\s*\)',src):
        hints.append('f.bind 收到了常数。用实际姿态、速度或接触而非固定值作为输入。')
    for v in re.findall(r'(\w+)\s*=\s*f\.bind\s*\(',src):
        if re.search(r'\b'+v+r'\s*\(',src):
            hints.append(f'{v} 是真实的数值，不能像函数一样调用。')
        if len(re.findall(r'\b'+v+r'\b',src))==1:
            hints.append(f'{v} 只有赋值。请在 f.signature 中实际用它影响几何、线宽或 C.tint 混色。')
    calls=[re.sub(r'\s+','',a) for a in re.findall(r'C\.hinges\(([^()]*?)\)',src)]
    if len(calls)>len(set(calls)):
        hints.append('多个 C.hinges 的实参完全相同。保持展开参考面不变，当前面的第 5 个参数应随姿态改变，使用当前量而非最大值。')
    if re.search(r'\.clip\(\w+\)\s*;[^{}]{0,220}?\.(?:fill|stroke)\(\s*\)',src,re.S):
        hints.append('clip(path) 不会自动设置当前路径，填充和描边要传入同一个 path。')
    if not re.search(r'\bg\.(?:fillRect|drawImage)\b',src):
        hints.append('检查露底区域是否正确，画布初始颜色可能为黑色。')
    return hints
