"""Grounding checks and diversity-aware ordering after generation, independent of token sampling."""
from .c2v_fields import norm,grams
import math

def jac(a,b):
    return len(a&b)/max(1,len(a|b))
def affinity(a,b):
    return len(grams(a)&grams(b))/max(1,min(5,len(grams(a))))
def features(item):
    # Ignore supplied words when comparing the variety of locked-style shots.
    style=item.get('design',{})
    methods=grams(style.get('technique',''))
    palette=grams(style.get('palette',''))
    behavior=grams(style.get('principle',''))
    moves=grams(' '.join(s['motion'] for s in item['shots']))
    applied=grams(' '.join(s['drawing']+s['end'] for s in item['shots']))
    return methods,palette,behavior,moves,applied
def similarity(a,b):
    if a[0] and b[0]:
        return sum(w*jac(x,y) for x,y,w in zip(a,b,(.37,.11,.32,.13,.07)))
    return .6*jac(a[3],b[3])+.4*jac(a[4],b[4])
def relevance(item):
    terms=[]
    for shot in item['shots']:
        draw,motion,end=shot['drawing'],shot['motion'],shot['end']
        linked=affinity(shot['scene'],draw+motion)
        style=affinity(item['style'],draw+motion)
        effect=affinity(item['style'],motion)
        # Exact prompt copying should never score as successful application.
        copy=max(jac(grams(z),grams(item['style'])) for z in (draw,motion,end))
        target=affinity(shot['next_scene'],end) if shot.get('next_scene') else .55
        terms.append(.32*linked+.20*style+.21*effect+.27*target-.22*max(0,copy-.35))
    return sum(terms)/len(terms)
def order(items,learned=None,rank=True):
    unique=[];pool=[];seen=set()
    for it in items:
        sig=norm(it['style']) if it.get('design') else norm(''.join(s['motion']+s['end'] for s in it['shots']))
        if sig and sig not in seen:
            unique.append(it);seen.add(sig)
    if not rank:return unique
    feats={it['index']:features(it) for it in unique}
    scores={it['index']:.5*relevance(it)+.5*(learned or {}).get(it['index'],.5) for it in unique}
    while unique:
        def utility(it):
            rep=max([similarity(feats[it['index']],feats[s['index']]) for s in pool]+[0.])
            return scores[it['index']]-.6*rep
        it=max(unique,key=utility)
        unique.remove(it)
        pool.append(it)
    return pool
