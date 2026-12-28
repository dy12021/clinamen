"""Parse numeric data only. The generated strings are labels and are never executed."""
import math,re,unicodedata
from .c2v_fields import norm
LABEL=r'([\w· ]{2,30})'
PATTERN=re.compile(r'驱动\s*[=:]\s*'+LABEL+r'\s*\|\s*属性\s*[=:]\s*'+LABEL+
                   r'\s*\|\s*强度\s*[=:]\s*(\d{1,3}%?(?:\s*,\s*\d{1,3}%?){4})[。.]?')
def parse_curve(raw):
    if not isinstance(raw,str):return None
    s=unicodedata.normalize('NFKC',raw).strip()
    m=PATTERN.fullmatch(s)
    if m is None:return None
    x,y,spec=m.groups()
    if not norm(x) or not norm(y) or norm(x)==norm(y):return None
    values=[int(t.strip().rstrip('%')) for t in spec.split(',')]
    if max(values)>100 or min(values)<0 or len(set(values))==1:return None
    return dict(driver=x.strip(),parameter=y.strip(),percent=values)

def label_prefix(driver,parameter):
    """Names explicitly supplied by the caller. They are never predicted or scored as correct."""
    if (not all(isinstance(q,str) and re.fullmatch(LABEL,unicodedata.normalize('NFKC',q)) and norm(q)
                for q in [driver,parameter]) or norm(driver)==norm(parameter)):
        raise ValueError('Expected two distinct labels, each with 2–30 letters, numbers, spaces or ·')
    return '驱动='+driver+'｜属性='+parameter+'｜强度='

def follows(curve,trend):
    if trend is None:return True
    if trend not in ('up','down'):raise ValueError('Invalid direction')
    z=1 if trend=='up' else -1
    return all((b-a)*z>=0 for a,b in zip(curve['percent'],curve['percent'][1:]))

def curve_value(curve,value,low=0.,high=1.):
    """Map a normalized driver to [low,high]. Clamp finite out-of-bounds inputs."""
    if not isinstance(curve,dict):raise ValueError('Expected a control curve')
    pts=curve.get('percent')
    if (not isinstance(pts,(list,tuple)) or len(pts)!=5 or
        any(type(p)!=int or not 0<=p<=100 for p in pts)):
        raise ValueError('Exactly five integer percentages are required')
    if any(type(n) not in (int,float) or not math.isfinite(n) for n in [value,low,high]) or high<low:
        raise ValueError('Driver and ordered limits must be finite')
    t=min(1,max(0,value))*4
    i=min(3,int(t))
    fraction=t-i
    q=((1-fraction)*pts[i]+fraction*pts[i+1])/100
    return (1-q)*low+q*high
