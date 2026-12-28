"""A second reader. Report risks for the caller to inspect without affecting the output order or eligibility."""
import hashlib,json
from pathlib import Path
from .c2v_transfer_extra import digest,project
from .c2v_transfer import scores

def read_notice(root,parent):
    info=root['notice']
    source=Path(__file__).with_name('notice.json')
    if hashlib.sha256(source.read_bytes()).hexdigest()!=info['sha256']:
        raise ValueError('Damaged Code2Video advisory model')
    h=json.loads(source.read_text('utf8'))
    if h['parent']!=parent['sha256'] or h['sha_adapter']!=parent['sha_adapter']:return None
    if (h.get('mode')!='notice' or h['sha_base']!=parent['sha_base'] or h['names']!=['text']
        or h['sha_prompt']!=digest(h['names']) or len(h['w'])!=4096):
        raise ValueError('Incompatible Code2Video advisory reader')
    return dict(h,sha256=info['sha256'])

def mark(rows,checks,head,vector):
    indices=[]
    for row,value in zip(rows,scores(head,vector),strict=True):
        i=row['index']
        flag=bool(value>=head['threshold'])
        checks[i].update(advisory_score=float(value),advisory_flag=flag)
        if flag and not checks[i]['veto']:indices.append(i)
    return dict(inspect_indices=indices,checked=len(rows),sha256=head['sha256'],threshold=head['threshold'])

def advise(engine,items,checks,head):
    vector,_=project(engine,items,head['names'])
    return mark(items,checks,head,vector)
