"""Compose a staging plan from a separate, open-vocabulary Clinamen draw.

The instruction backbone writes continuous camera motion. The trained frame adapter
then receives that spatial plan as context. Never edit the original scene or use
failed generations as defaults.
"""
from copy import deepcopy
import re
from .c2v_fields import norm,grams
from .sampling import SamplingPolicy
from .stylewords import forbidden

VERSION='clinamen-staging-1'
FIELDS=(('场景','setting'),('构图','composition'),('调度','blocking'),('运镜','camera'),('落幅','ending'))

def sample_cues(source,payload,art_cues,state,trace):
    if payload['cue']:
        return [payload['cue']]*payload['n']
    seed=payload['seed']+40639
    # The cue proposer sees only its fixed neutral prefix. This text is for post-sampling checks.
    exclusions=' '.join(payload['scenes']+[payload['next_scene'],payload['style']]+art_cues)
    words,diag,attempts=source.cues(payload['n'],seed,SamplingPolicy(**payload['policy']),exclusions,payload['avoid'])
    state['staging_cue_sampling']=dict(diag,seed=seed,sha256=source.info['v1']['sha256'])
    trace.update(staging_cues=words,staging_cue_attempts=attempts)
    return words

def prompt(task,topic,style,cue,avoid,previous='',after=''):
    extra=('沿用上一镜的空间关系和落幅「'+previous+'」。' if previous else '')
    if after:extra+='下一镜「'+after+'」。'
    if avoid:extra+='排除「'+avoid+'」。'
    look=(f'画法与色彩「{style}」。' if style else
          '只安排原文主体的空间和运动。始终用原文主体的名字，勿虚构道具。画面占比用百分数，合计不超过百分之百。')
    user=(f'动画原文「{topic}」。'+look+f'空间灵感「{cue}」。'+extra+
          '为这段文案拍一个具体可见的连续镜头。保持原文指定的主体、动作和约束。原文留白处由你创作。'
          '把灵感中的关系转成一个有辨识度的实景和观察角度，不写灵感词本身，也不把它充当道具。'
          '安排一段与主体自身运动不同的摄影机运动，使观众从空间关系的改变看清事件。'
          '场景、位置、路径、视线和遮挡须在同一个空间里一致。只输出一行中文，每项约35字，严格按以下顺序填值。'
          '场景=具体地点、时间、标志性环境｜构图=首帧视点、分区、主体方位与占幅｜调度=主体在环境中的行进路线和遮挡变化｜'
          '运镜=相机从哪里出发、如何移动、看向哪里、近远景相对位移｜落幅=末帧视点和主体位置及余留景物')
    return '<|im_start|>user\n'+user+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'

def parse(raw,q):
    parts=re.split(r'[｜|]',raw.strip())
    if len(parts)!=len(FIELDS):raise ValueError('field count')
    obj={}
    for (label,key),text in zip(FIELDS,parts,strict=True):
        m=re.fullmatch(label+r'\s*[=＝:：]\s*(.+)',text.strip())
        if not m:raise ValueError('label '+key)
        value=m.group(1).strip()
        if not 6<=len(value)<=115 or re.search(r'[\x00-\x1f<>=＝\x60]|待定|同上|无法回答|字数限制|(.{3,12})\1{2,}',value):
            raise ValueError('invalid '+key)
        obj[key]=value
    if len(set(obj.values()))!=len(FIELDS):raise ValueError('duplicate')
    text=' '.join(obj.values())
    if any(k in text.casefold() for k in forbidden(q['avoid'])):raise ValueError('avoid')
    cue=norm(q['cue'])
    if cue and cue not in norm(q['topic']+q['style']) and cue in norm(text):
        raise ValueError('literal cue')
    return obj

def review_fragments(plan,q):
    """Flag repeated pieces of a cue in the world, without changing eligibility.

    Single hits, user-specified terms and references to the established style
    are not evidence. A creator still checks the setting against the brief.
    """
    extra=grams(q['cue'])-grams(q['topic'])-grams(q['style'])-grams(q.get('after',''))
    hints=extra & grams(plan['setting'])
    repeated=set().union(*(grams(v) for k,v in plan.items() if k!='setting'))
    return sorted(hints & repeated)

def stage(engine,payload,result,cues,*,originals=None):
    state=result['status']
    trace=result['_trace']
    rows=deepcopy(result['directions'])
    items=[d for d in rows if d['index']<len(cues) and cues[d['index']]]
    log=trace['staging']=[]
    policy=SamplingPolicy(**payload['policy'])
    if policy.sampling_scope not in ('output','all'):
        policy=SamplingPolicy(sampling_scope='output',top_p=.93)
    for j in range(len(payload['scenes'])):
        pending=items[:]
        for attempt in range(2):
            if not pending:break
            queries=[]
            for d in pending:
                s=d['shots'][j]
                prev=d['shots'][j-1]['staging'] if j else None
                # The full painting prescription belongs to the renderer. Figurative names
                # for brushwork should never be interpreted as props by the scene planner.
                look='' if originals is not None and d.get('design') else d['style']
                queries.append(dict(task='staging',topic=s['scene'],style=look,cue=cues[d['index']],
                                    previous=(prev['setting']+'。'+prev['ending']) if prev else '',
                                    after=s.get('next_scene',''),avoid=payload['avoid']))
            seed=payload['seed']+50753+1031*j+521*attempt
            outputs=engine.complete(queries,'chat',seed,policy,stats=state['routing'],trace=trace,prompt=prompt)
            retry=[]
            for d,q,raw in zip(pending,queries,outputs,strict=True):
                record=dict(index=d['index'],shot=j,attempt=attempt,seed=seed,request=q,prompt=prompt(**q),raw=raw)
                log.append(record)
                # Source nouns are for validation only. Do not add them to the camera prompt.
                check_q=q if originals is None else dict(q,cue=originals[d['index']])
                try:
                    plan=parse(raw,check_q)
                    if originals is not None and d.get('cue'):
                        parse(raw,dict(q,cue=d['cue']))
                except ValueError as error:
                    record['error']=str(error)
                    retry.append(d)
                    continue
                d['staging_cue']=q['cue']
                d['shots'][j]['staging']=plan
                repeated=review_fragments(plan,check_q)
                if repeated:
                    record['review']={'check_repeated_cue_fragments':repeated}
            pending=retry
            if policy.rank_min==policy.rank_max:break
        items=[d for d in items if 'staging' in d['shots'][j]]
    valid={d['index'] for d in items}
    review=[dict(index=r['index'],shot=r['shot'],**r['review']) for r in log if 'review' in r and r['index'] in valid]
    state['staging']=dict(template=VERSION,backend='Qwen3.5-9B',adapter='chat',policy=policy.as_dict(),review=review,
                          eligible=len(rows),complete=len(items),dropped=[d['index'] for d in rows if d not in items])
    result.update(directions=items,selected=items[0]['index'] if items else None)
    state.update(kept=len(items))
    if not items and rows:state.update(output='empty',reason='no-complete-staging')
    return result

def frame_topic(shot):
    topic=shot['scene']
    plan=shot.get('staging')
    if plan:
        for key in ('setting','composition','camera','blocking'):
            chunk='。'+plan[key]
            if len(topic+chunk)<=220:topic+=chunk
    return topic
