"""A small declarative path for material-bound graphics. The input has no expression language."""
import re
from copy import deepcopy
from .job import BASE,require,number,clean_string,handoff,load_job,keep_checks

COLORS={'ground','front','reverse','edge','accent','light'}
UNITS={'light':('明度比例',[0.,1.]), 'width':('画幅短边千分比',[.7,8.]),
       'depth':('画幅短边千分比',[1.,20.]), 'length':('轮廓长度比例',[0.,1.])}
def check_sheet(p):
    require(isinstance(p,dict) and p.get('geometry') in ('radial','strip','wave'),'选择与运动相符的承载面几何。')
    require(p.get('effect') in UNITS,'effect 取 light、width、depth 或 length。')
    require(type(p.get('count'))==int and 3<=p['count']<=40,'分片为 3 到 40 的整数。')
    require(type(p.get('support'))==bool,'support 应为布尔值。')
    require(all(number(p.get(k)) and 0<=p[k]<=1 for k in ('start','end')),'起止量需要在 0 到 1 内。')
    require(p['geometry']=='wave' or abs(p['start']-p['end'])>=.04,'面板起止角度应当有差别。')
    require(isinstance(p.get('marks'),list) and 1<=len(p['marks'])<=24,'表面要有 1 到 24 项自定图案。')
    for m in p['marks']:
        require(isinstance(m,dict) and m.get('kind') in ('ellipse','rect','path','line','polygon') and m.get('color') in COLORS,'检查图案形状或配色角色。')
        require(type(m.get('copies',1))==int and 1<=m.get('copies',1)<=48,'copies 为 1 至 48 之间的整数。')
        if m['kind']=='polygon':
            points=m.get('points')
            require(isinstance(points,list) and 3<=len(points)<=400 and all(isinstance(pt,list) and len(pt)==2 and
                    all(number(num) and 0<=num<=1 for num in pt) for pt in points),'polygon 的 points 是归一化点坐标。')
            m['d']='M'+' L'.join(' '.join(f'{v*1000:.4f}' for v in point) for point in points)+'Z'
            m['kind']='path'
        if m['kind']=='path':
            d=m.get('d')
            require(clean_string(d) and len(d)<=4000 and re.fullmatch(r'[\d MmZzQqCcLlHhVvSsTtAa.,\t\r\n+\-]+',d) and d.lstrip()[0].lower()=='m',
                    '路径只接受 SVG path 的数字和绘图指令。')
        else:
            require(all(number(m.get(k)) and 0<=m[k]<=1 for k in ('x','y')) and
                    all(number(m.get(k)) and -2<=m[k]<=2 for k in ('w','h')),'图形需要 x、y、w、h，使用局部归一化坐标。')
            require(m['kind']=='line' or min(m['w'],m['h'])>0,'图形尺寸必须大于零。')
    return True

def recipe(spec, *, local=False):
    """Return editable surface inputs. Never send the editor's private notes in repaint requests."""
    look=spec['look']
    out={k:deepcopy(look[k]) for k in ('surface','signature','palette')}
    out.update(title=spec.get('title',''),shots=[])
    for shot in spec['shots']:
        require(isinstance(shot.get('sheet'),dict),'本工程未使用分片表面。自由绘制请用 draw 模式返修。')
        item=deepcopy(shot['sheet'])
        for key in ('action','carry','milestones'):
            if key in shot:item[key]=deepcopy(shot[key])
        if shot['probe'].get('pattern'):item['verify']=deepcopy(shot['probe']['pattern'])
        out['shots'].append(item)
    if local and 'notes' in spec:out['notes']=deepcopy(spec['notes'])
    return out

def material(job):
    return recipe(load_job(job),local=True)

def translate(job,record):
    spec=handoff(job)['data']['draft']
    require(isinstance(record,dict) and all(clean_string(record.get(k)) for k in ('title','signature','surface')),'缺少标题或表面方案。')
    require(isinstance(record.get('palette'),dict) and set(record['palette'])==COLORS,'配色应完整提供六个角色的色值。')
    require(isinstance(record.get('shots'),list) and len(record['shots'])==len(spec['shots']),'须为原动作序列逐一设计图形。')
    notes=spec.get('notes',record.get('notes',['模型提供表面设计数据。几何、色彩分层与约束测量使用本地材料工具。原文优先，仍须复看。']))
    require(isinstance(notes,list) and all(map(clean_string,notes)),'notes 仅接受文字列表。')
    spec.update(title=record['title'],look=dict(signature=record['signature'],surface=record['surface'],
                palette=record['palette'],avoid=['图案脱离承载面','起止状态雷同']),
                notes=notes)
    for s,p in zip(spec['shots'],record['shots'],strict=True):
        old=dict(s)
        p=deepcopy(p)
        check_sheet(p)
        ctrl=s.get('control')
        if not ctrl:
            ctrl=dict(driver='表面曲率' if p['geometry']=='wave' else '展开程度',
                      parameter=dict(light='轮廓明度',width='边线宽度',length='轮廓长度',depth='投影深度')[p['effect']],origin='agent',
                      reason='原方向没有可用曲线，以明确的动作比例驱动局部绘制。',percent=[0,25,50,75,100])
        ctrl['unit'],ctrl['range']=UNITS[p['effect']]
        # Position probes away from degenerate, nearly-closed poses.
        at=.72 if p['end']>=p['start'] else .28
        probe=dict(at=at,box=[.12,.10,.76,.68] if p['geometry']=='radial' else [.09,.16,.82,.68],
                   metric='difference',contained=True)
        if 'verify' in p:probe['pattern']=p['verify']
        relation='以图案锚点处的投影曲率驱动' if p['geometry']=='wave' else '以展开程度驱动'
        s.update(sheet={k:p[k] for k in ('geometry','effect','marks','count','support','start','end')},
                 action=p['action'],carry=p['carry'],camera='固定机位，完整保留承载面及其投影',
                 construction=f"{p['geometry']}，基础分段 {p['count']}，按共用顶点逐片映射，{relation}局部画法。",
                 control=ctrl,probe=probe)
        if 'milestones' in p:s['milestones']=p['milestones']
        keep_checks(old,s)
    return load_job(job,spec),(BASE/'sheet.js').read_text('utf8')
