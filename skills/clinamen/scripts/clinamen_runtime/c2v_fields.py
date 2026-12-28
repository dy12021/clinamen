"""Parse model output without inventing a missing style, cue, motion or transition."""
import re
import unicodedata
from .stylewords import forbidden
LABELS={'design':('技法','配色','规律'),'apply':('造型','联动','收尾')}
NAMES={'design':('technique','palette','principle'),'apply':('drawing','motion','end')}
def norm(t):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t)).casefold()
def grams(t):
    s=norm(t)
    return {s[i:i+2] for i in range(len(s)-1)}
def split(raw,task,strict=False):
    text=raw.strip()
    if not text or '\n' in text: return ()
    parts=re.split(r'[｜|]',text)
    if len(parts)!=3:return ()
    out=[]
    for lab,field in zip(LABELS[task],parts):
        m=re.match(r'^'+lab+r'\s*[=:：＝]\s*(.*)$',field.strip())
        if not m and (strict or re.search(r'[=＝]',field)):return ()
        phrase=(m.group(1) if m else field).strip(' ，,。；;')
        if not phrase or not norm(phrase):return ()
        out.append(phrase)
    return tuple(out)
def failures(fields,request):
    if not fields:return ['format']
    txt='，'.join(fields)
    topic=request.get('topic','')
    style=request.get('style','')
    next_scene=request.get('next_scene','')
    cue=request.get('cue','')
    why=[]
    if any(k in txt.casefold() for k in forbidden(request.get('avoid',''))):why.append('avoid')
    if cue and norm(cue) not in norm(topic+style+next_scene) and norm(cue) in norm(txt):why.append('literal-cue')
    if re.search(r'提示词|原物|写一行|所给|灵感来源|不指定|代码动画|不出现|无法回答|不适用|字数|<\||[={}<>]|[。；]?(?:略|同上|无)$|（无）|待定|示例|按要求|画风提案|绘制指示|【|\x60{3}',txt):
        why.append('meta')
    if len(set(fields))<3 or re.search(r'(.{2,14})\1{2,}',txt):why.append('repetition')
    lo=(2,4,8) if request['task']=='design' else (7,8,6)
    if any(len(norm(f))<m or len(f)>70 for f,m in zip(fields,lo)):why.append('length')
    if request['task']=='apply':
        if not next_scene and re.search('转场|下一[帧幕个幅]|过渡到|衔接到|切到|变为下一',fields[2]):
            why.append('unrequested-cut')
        if norm(fields[1]) in norm(style) or norm(fields[1]) in norm(topic):
            why.append('copied-motion')
        if len(grams(txt)&grams(topic))==0 and len(norm(topic))>3: why.append('no-literal-anchor')
    return why
def record(raw,req):
    fields=split(raw,req['task'])
    issues=failures(fields,req)
    return dict(raw=raw,fields=fields,issues=issues,strict=bool(split(raw,req['task'],True)))
