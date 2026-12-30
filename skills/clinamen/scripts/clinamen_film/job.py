"""Plain data crosses the boundary from the language model. No model strings are executable."""
import importlib.util
import hashlib
import json
import math
import os
import re
import sys
from .translation import build_notes
from pathlib import Path

BASE = Path(__file__).resolve().parent
SKILL = BASE.parents[1]
FORMAT = 'clinamen-film/1'

def digest(blob):
    return hashlib.sha256(blob if isinstance(blob,bytes) else blob.encode('utf-8')).hexdigest()

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def dump(data):
    return json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)

def save(path,data):
    Path(path).write_text(dump(data)+'\n',encoding='utf-8')

def require(cond, message):
    if not cond:raise ValueError(message)

def clean_string(s):
    return isinstance(s,str) and bool(s.strip())

def number(v):
    return type(v) in (float,int) and math.isfinite(v)

def safe_file(folder,name):
    folder=Path(folder).resolve()
    dest=folder/name
    require(dest.parent.resolve()==folder and dest.resolve().parent==folder and not dest.is_symlink()
            and dest.name not in ('','.','..') and not (dest.is_file() and dest.stat().st_nlink>1),
            f'Unexpected path {name}')
    return dest

def backend():
    if os.getenv('CLINAMEN_PROJECT'):
        entry=Path(os.environ['CLINAMEN_PROJECT'])/'clinamen.py'
    elif (SKILL/'clinamen.py').is_file():
        entry=SKILL/'clinamen.py'
    else:
        entry=SKILL.parents[1]/'clinamen.py'
    require(entry.is_file(),'未找到本机 Clinamen。用 --plan 读取已有方案，或通过 --provided-style 使用已经选定的画风。')
    spec=importlib.util.spec_from_file_location('_film_host',entry)
    api=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(api)
    return api

def valid_curve(c):
    return isinstance(c,dict) and all(clean_string(c.get(k)) for k in ('driver','parameter')) and c['driver']!=c['parameter'] and (
        isinstance(c.get('percent'),list) and len(c['percent'])==5 and
        all(type(a)==int and 0<=a<=100 for a in c['percent']) and len(set(c['percent']))>1)

def raw_plan(plan):
    if isinstance(plan,(str,Path)):plan=read(plan)
    require(isinstance(plan,dict),'--plan 需要 JSON，支持原始方案或一条含 style 和 shots 的方向。')
    if 'directions' not in plan and 'style' in plan:
        plan={'directions':[dict(plan,index=plan.get('index',0))]}
    items=plan.get('directions')
    require(isinstance(items,list) and items,'本次未取得可用方向。保留原始记录，禁止套用默认画风。')
    seen=set()
    for it in items:
        require(isinstance(it,dict) and clean_string(it.get('style')) and isinstance(it.get('shots'),list) and
                1<=len(it['shots'])<=12,'方向缺少画风或 1 至 12 个镜头')
        n=it.get('index')
        require(type(n)==int and n>=0 and n not in seen,'每条方向必须有不同的非负整数 index')
        seen.add(n)
        for s in it['shots']:
            require(isinstance(s,dict) and clean_string(s.get('scene')),'每个镜头都需要 scene')
            if 'staging' in s:
                st=s['staging']
                require(isinstance(st,dict) and all(clean_string(st.get(k)) for k in
                        ('setting','composition','blocking','camera','ending')),'镜头方案须有场景、构图、调度、运镜和落幅')
            a=s.get('frame_direction')
            if a is not None:
                require(isinstance(a,dict) and all(clean_string(a.get(k)) for k in
                        ('layout','shape','color','motion','implementation')),'整幅画面指令缺少字段')
    return plan

def advisory(plan):
    state=plan.get('status',{})
    art=state.get('transfer_review',{}).get('advisory',{}).get('inspect_indices',[])
    scene=[r['index'] for r in state.get('staging',{}).get('review',[])]
    return list(dict.fromkeys([*art,*scene]))

def shortlist(plan):
    return [dict(index=d['index'],style=d['style'],shots=len(d['shots']),inspect=d['index'] in advisory(plan),
                 frames=[dict(layout=s['frame_direction']['layout'],shape=s['frame_direction']['shape'],
                              review=s.get('frame_review',[])) for s in d['shots'] if s.get('frame_direction')],
                 curves=sum(valid_curve(s.get('control')) for s in d['shots']),
                 **({'staging':[s.get('staging') for s in d['shots']]} if any('staging' in s for s in d['shots']) else {}))
            for d in plan['directions']]

def source_files(folder):
    return tuple(safe_file(folder,k) for k in ('brief.json','options.json','selected.json'))

def source_key(folder):
    return digest('\n'.join(digest(f.read_bytes()) for f in source_files(folder)))

def scaffold(job,brief,plan,item):
    n=len(item['shots'])
    total=brief['frames']
    require(total>=n*2,'至少每镜两帧。')
    parts=[]
    for i,s in enumerate(item['shots']):
        c=s.get('control')
        control=None
        if valid_curve(c):
            control={k:c[k] for k in ('driver','parameter','percent')}
            control.update(origin='clinamen',unit='',range=None)
        parts.append(dict(scene=s['scene'],frames=round((i+1)*total/n)-round(i*total/n),
            camera='',construction='',action=s.get('motion',''),carry=s.get('end',''),
            control=control,probe=dict(at=.55,box=[0,0,1,1],metric='difference')))
        a=s.get('frame_direction')
        if a:
            parts[-1].update(camera=a['layout'],construction=a['shape']+'。'+a['implementation'])
        if 'staging' in s:
            st=s['staging']
            p=parts[-1]
            p.update(camera=st['composition']+'。'+st['camera'],carry=st['ending'],
                     action='。'.join(filter(None,(st['blocking'],p['action']))),
                     construction='。'.join(filter(None,(st['setting'],p['construction']))))
    return dict(format=FORMAT,source=source_key(job),width=brief['width'],height=brief['height'],fps=brief['fps'],frames=total,
        look=dict(palette={},surface='',signature='',avoid=[]),shots=parts)

def choose(folder,index=None):
    job=Path(folder).resolve()
    brief_path,options_path,selected_path=source_files(job)
    brief=read(brief_path)
    opt=raw_plan(options_path)
    if index is None:index=opt['directions'][0]['index']
    item=next((r for r in opt['directions'] if r['index']==index),None)
    require(item is not None,'未找到这个原始编号，先查看 options.json')
    dest=safe_file(job,'film.json')
    scene=safe_file(job,'scene.js')
    stamp=safe_file(job,'initial.json')
    if dest.exists() or selected_path.exists() or scene.exists():
        require(stamp.is_file() and dest.is_file() and scene.is_file(),'目录已有工程。换新目录，或用 --plan 指向已有 options.json。')
        initial=read(stamp)
        require(all(digest(p.read_bytes())==initial.get(p.name) for p in [dest,scene]) and
                initial['source']==source_key(job),'工程已编辑，拒绝覆盖。用新目录并传 --plan 原目录/options.json --choose 编号。')
    save(selected_path,item)
    save(dest,scaffold(job,brief,opt,item))
    scene.write_text((BASE/'starter.js').read_text('utf-8'),encoding='utf8')
    save(stamp,{'source':source_key(job),**{p.name:digest(p.read_bytes()) for p in (dest,scene)}})
    note=handoff(job)
    safe_file(job,'HANDOFF.md').write_text(note['instructions']+'\n\n## 本片输入数据\n\n~~~json\n'+dump(note['data'])+'\n~~~\n',encoding='utf8')
    return dict(job=str(job),chosen=index,options=shortlist(opt),next='阅读 HANDOFF.md，完成 film.json 和 scene.js，再运行 proof。')

def start(folder,brief,*,beats=None,plan=None,provided_style=None,choice=None,seconds=None,
          width=1920,height=1080,fps=30,**options):
    job=Path(folder).expanduser().resolve()
    require(clean_string(brief),'需要一句文案或主题。')
    require(type(fps)==int and 1<=fps<=120 and all(type(v)==int and 64<=v<=8192 and v%2==0 for v in [width,height]),'尺寸应为偶数，帧率 1 至 120')
    require(seconds is None or number(seconds) and seconds>0,'片长应为正数')
    require(beats is None or isinstance(beats,(list,tuple)) and 1<=len(beats)<=12 and all(map(clean_string,beats)),'beat 是 1 至 12 个可见动作。')
    require(not (plan is not None and provided_style is not None),'--plan 和 --provided-style 只能选一个')
    require(not (plan is not None and beats),'已有方案包含镜头，不能默默替换为另一组动作。')
    if plan is not None or provided_style is not None:
        require(not options,'使用已有方向时无需重复传采样参数。')
    if provided_style is not None:require(clean_string(provided_style),'已有画风不能为空。')
    require(not job.exists() or (job.is_dir() and not any(job.iterdir())),'请为新工程指定空目录，已有结果不会被覆盖。')
    if seconds is not None:require(round(seconds*fps)>=2,'片长太短，每镜至少两帧。')
    job.mkdir(exist_ok=True,parents=True)
    beats=list(beats or [brief])
    if provided_style is not None:
        origin='supplied-style'
        plan={'index':0,'style':provided_style,'shots':[{'scene':b} for b in beats]}
    elif plan is not None:
        origin='imported-plan'
    else:
        origin='local-model'
        require(all(len(b)<=220 for b in beats),'文案不必删减，把它保存在 --brief-file，另用 --beat 给每镜不超过 220 字的动作。')
        plan=backend().generate(beats[0],medium='code2video',shots=beats[1:],controls=True,
                                trace=str(job/'model-trace.json'),**options)
    opt=raw_plan(plan)
    selected=opt['directions'][0] if choice is None else next((s for s in opt['directions'] if s['index']==choice),None)
    if selected is None:
        save(safe_file(job,'options.json'),opt)
        raise ValueError('未找到该编号。本次方向已保留在 options.json。请用 --plan 在新目录重试。')
    n=len(selected['shots'])
    length=round((seconds or max(6,5*n))*fps)
    require(length>=2*n,'片长太短，每镜至少两帧。')
    doc=dict(brief=brief,origin=origin,frames=length,width=width,height=height,fps=fps,
             settings=options,automatic_duration=seconds is None,lock_staged_controls=True)
    save(job/'brief.json',doc)
    save(job/'options.json',opt)
    return choose(job,choice)

def handoff(folder):
    """Only return an instruction string plus untrusted data. No code is loaded from a job."""
    job=Path(folder).resolve()
    brief,plan,selected=(read(f) for f in source_files(job))
    draft=read(safe_file(job,'film.json'))
    require(draft.get('source')==source_key(job) and selected in raw_plan(plan)['directions'],'交接数据与原始方向不符。')
    return dict(instructions=(BASE/'director.md').read_text('utf8')+'\n\n'+(BASE/'craft.md').read_text('utf8'),
        data=dict(input=brief,selection=selected,review_index=selected['index'] in advisory(plan),
                  beat_review=build_notes(selected),draft=draft))

def load_job(folder,spec=None):
    job=Path(folder).resolve()
    if spec is None:spec=read(safe_file(job,'film.json'))
    require(isinstance(spec,dict),'film.json 须为对象。')
    require(spec.get('source')==source_key(job),'来源文件已变化，请比较 brief.json、options.json、selected.json。')
    brief,options,pick=(read(p) for p in source_files(job))
    require(pick in raw_plan(options)['directions'],'选中方向必须来自原始候选。')
    require(spec['frames']==brief['frames'] or brief['automatic_duration'],'总帧数须符合指定片长。')
    require(all(type(spec[k])==int and spec[k]==brief[k] for k in ('width','height','fps')),'画幅或帧率偏离任务设置。')
    validate(spec,pick,lock_staged_controls=brief.get('lock_staged_controls',False))
    return spec

def keep_checks(previous, candidate):
    """Keep accepted story events and attachment tests when the model proposes a revision."""
    before=previous.get('probe') or {}
    probe=candidate.get('probe')
    require(isinstance(probe,dict),'返修需要保留有效的 probe。')
    for name in ('pattern','contained'):
        if before.get(name):
            require(name not in probe or probe[name]==before[name],
                    '不能通过返修改动已确认的图案计数或承载范围。需要调整时，先由创作端核对原文后编辑 film.json。')
            probe[name]=before[name]
    original=previous.get('milestones',[])
    if original:
        revised=candidate.setdefault('milestones',original)
        require(isinstance(revised,list) and all(event in revised for event in original),
                '不能在返修中删除或改写已确认的剧情检查。请先由创作端复核。')

def validate(spec,pick,*,lock_staged_controls=False):
    require(spec.get('format')==FORMAT,'无法识别的 film.json 版本。')
    look=spec.get('look') or {}
    require(isinstance(look,dict),'look 必须为对象。')
    colors=look.get('palette',{})
    require(isinstance(colors,dict) and colors and all(clean_string(k) and isinstance(v,str) and
        re.fullmatch(r'#[0-9a-fA-F]{6}',v) for k,v in colors.items()),'look.palette 需要角色名到十六进制 RGB 色值的映射。')
    require(all(clean_string(look.get(k)) for k in ['surface','signature']),'明确 look.surface 的实现方法和 look.signature 的可见标志。')
    require(type(spec['frames'])==int and spec['frames']>=2 and type(spec['fps'])==int and 1<=spec['fps']<=120,'帧数或帧率无效。')
    shots=spec['shots']
    require(isinstance(shots,list) and len(shots)==len(pick['shots']),'镜头数量与选择的动作序列不符。')
    for i,(p,s) in enumerate(zip(shots,pick['shots'],strict=True)):
        def ok(cond,t):
            require(cond,f'第 {i+1} 镜 {t}')
        ok(isinstance(p,dict) and p.get('scene')==s.get('scene'),'不能替换原始主题，用 action 描述具体动作。')
        ok(type(p.get('frames'))==int and p['frames']>=2,'至少两帧')
        ok(all(clean_string(p.get(k)) for k in ['camera','action','construction','carry']),'补齐 camera、action、construction、carry')
        c=p.get('control')
        locked=lock_staged_controls and 'staging' in s and valid_curve(s.get('control'))
        if locked:
            ok(isinstance(c,dict) and c.get('origin')=='clinamen' and
               all(c.get(k)==s['control'][k] for k in ('driver','parameter','percent')),
               '已锁定分镜的原始控制量。请保留 driver、parameter、percent 及来源。')
        if c is not None:
            ok(valid_curve(c),'控制量需要不同的名称、0 至 100 的五点整数强度和可见变化。')
            if c.get('origin')=='clinamen':
                original=s.get('control') or {}
                ok(all(c[k]==original.get(k) for k in ('driver','parameter','percent')),'调整过模型数据，请标注 origin 为 agent，说明原因。')
            else:
                ok(c.get('origin') in ('agent','supplied') and clean_string(c.get('reason')),'自定量或补充的曲线请注明 origin 和 reason。')
            limits=c.get('range')
            ok(isinstance(limits,list) and len(limits)==2 and all(map(number,limits)) and limits[1]>limits[0] and clean_string(c.get('unit')),'填写绘制范围 range=[低,高] 与单位 unit。')
            trend=c.get('trend')
            ok(trend in (None,'up','down'),'trend 仅限 up 或 down，非单调时省略。')
            if trend:ok(all((b-a)*(1 if trend=='up' else -1)>=0 for a,b in zip(c['percent'],c['percent'][1:])),'曲线与预期单调方向相反。')
        else:ok(clean_string(p.get('unbound')),'无数值联动时，用 unbound 说明采用的几何关系或静止原因。')
        test=p.get('probe') or {}
        ok(isinstance(test,dict),'probe 必须为对象。')
        at=test.get('at');box=test.get('box');metric=test.get('metric')
        ok(number(at) and 0<=at<=1,'probe.at 是镜内的取样进度 0 到 1。')
        ok(isinstance(box,list) and len(box)==4 and all(number(v) and 0<=v<=1 for v in box)
           and min(box[2:])>0 and box[0]+box[2]<=1.000001 and box[1]+box[3]<=1.000001,'probe.box 需为画面内的归一化 [x,y,w,h]。')
        ok(metric in ('difference','luma','color','edge'),'probe.metric 必须为 difference、luma、color 或 edge。')
        if metric!='difference':
            ok(c is not None and test.get('sense') in ('more','less'),'指定数值从低到高时，画面指标是 more 还是 less。')
            if metric=='color':ok(test.get('key') in colors,'probe.key 需要是 palette 中的颜色名。')
        if 'key' in test:ok(test['key'] in colors,'probe.key 不在配色表。')
        if 'contained' in test:ok(type(test['contained']) is bool,'contained 只接受布尔值。')
        if 'pattern' in test:
            verify=test['pattern']
            ok(isinstance(verify,dict) and verify.get('kind') in ('crests','islands')
                and type(verify.get('count'))==int and 1<=verify['count']<=100 and
                number(verify.get('at')) and 0<=verify['at']<=1,'pattern 要求 kind、count 和 at。')
        marks=p.get('milestones',[])
        ok(isinstance(marks,list) and len(marks)<=16,'milestones 需为不超过十六项的列表。')
        for mark in marks:
            ok(isinstance(mark,dict) and clean_string(mark.get('expect')),'标明要验证的文案事件。')
            ok(number(mark.get('at')) and 0<=mark['at']<=1,'事件检查时刻须在镜内。')
            box=mark.get('box')
            ok(isinstance(box,list) and len(box)==4 and all(number(v) and 0<=v<=1 for v in box)
               and min(box[2:])>0 and box[0]+box[2]<=1.000001 and box[1]+box[3]<=1.000001,'事件检查区域不合法。')
            op=mark.get('metric')
            ok(op in ('color','luma','edge','motion'),'事件可检查色彩、亮度、边缘或与指定帧的差异。')
            if op=='color':ok(mark.get('key') in colors,'事件检查缺少目标颜色。')
            if op=='motion':ok(number(mark.get('from')) and 0<=mark['from']<=1 and mark['at']!=mark['from'],'motion 要指定不同的 from 和 at。')
            bounds=[mark.get('min',0),mark.get('max',10)]
            ok(('min' in mark or 'max' in mark) and all(number(z) and z>=0 for z in bounds)
               and bounds[0]<=bounds[1],'事件像素值至少写下限 min 或上限 max。')
    require(sum(s['frames'] for s in shots)==spec['frames'],'镜头时长合计与总帧数不相等。')
    return True
