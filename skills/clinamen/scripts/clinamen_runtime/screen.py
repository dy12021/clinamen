"""Pixel-only pairwise preference and history-aware visual shortlisting."""
from .vision import Encoder,torch,F,np
from .paths import CATALOG,check_role
from .c2v_paths import check_local
from .visual_head import pack,Eye,ReducedEye,feat_look,load_file
from .contour import structure
from pathlib import Path
import json,sys,subprocess
def decode_local_head(head):
    """Use the published feature center for all variants."""
    if head=='auto':head='eye02'
    if head not in ('eye01','eye02','eye02-r8'):raise ValueError('Invalid head')
    center=check_role('eye02')
    folder=center if head=='eye02' else check_role(head)
    meta=json.loads((folder/'head.json').read_text('utf8'))
    stats=load_file(center/'center.safetensors')
    name={'eye01':'lora.safetensors','eye02':'weights.safetensors','eye02-r8':'expanded-rank8.safetensors'}[head]
    weights=CATALOG[head]['files'][name][1]
    model=ReducedEye(meta['dim'],meta['rank'],0.) if head=='eye02' else Eye()
    model.load_state_dict(load_file(folder/name),strict=True)
    return head,meta,model.requires_grad_(False).eval(),weights,stats

def decode(p):
    p=Path(p).resolve(strict=True)
    if not p.is_file() or p.suffix.lower() not in {'.mp4','.avi','.mkv','.mov','.webm','.jpg','.jpeg','.png','.webp','.bmp'}:raise ValueError('Expected a local video or still')
    cap=['-v','error','-protocol_whitelist','file,pipe']
    meta=json.loads(subprocess.check_output(['ffprobe',*cap,'-select_streams','v:0','-show_streams','-of','json',str(p)],timeout=45))['streams'][0]
    if p.suffix.lower() in {'.jpg','.jpeg','.png','.webp','.bmp'}:count=1
    elif meta.get('nb_frames','').isdecimal():count=int(meta['nb_frames'])
    else:
        count=int(subprocess.check_output(['ffprobe',*cap,'-select_streams','v:0','-count_frames','-show_entries','stream=nb_read_frames','-of','csv=p=0',str(p)],timeout=180).strip())
    if count<1:raise ValueError('Empty video')
    idx=sorted({round((count-1)*t) for t in (.09,.2,.31,.42,.53,.64,.75,.86,.94)})
    expr='+'.join('eq(n\\,'+str(i)+')' for i in idx)
    data=subprocess.check_output(['ffmpeg','-nostdin',*cap,'-threads','3','-i',str(p),'-map','0:v:0','-an','-sn','-vf','select='+expr+',scale=384:224:flags=area','-fps_mode','passthrough','-frames:v',str(len(idx)),'-f','rawvideo','-pix_fmt','rgb24','pipe:1'],timeout=200)
    return torch.from_numpy(np.frombuffer(data,np.uint8).reshape(len(idx),224,384,3).copy()),idx
def choose(scores,sim,n,take,threshold,mix):
    if not 0<=mix<=1 or not 1<=take<=n:raise ValueError('Invalid diversity or keep count')
    rank=sorted(range(n),key=lambda i:-scores[i])
    selected=[];excluded={};history=list(range(n,len(sim)))
    while len(selected)<take:
        options=[]
        for i in rank:
            if i in selected:continue
            refs=history+selected
            near=max(refs,key=lambda j:sim[i][j]) if refs else None
            overlap=max(0,sim[i][near]) if refs else 0
            if near is not None and sim[i][near]>=threshold and mix>0:
                excluded[i]=dict(similar_to=near,cos=sim[i][near]);continue
            utility=1-rank.index(i)/max(n-1,1)
            options.append(((1-mix)*utility+mix*(1-overlap),i))
        if not options:break
        selected.append(max(options,key=lambda x:x[0])[1])
    return dict(raw_ranking=rank,selected=selected,similar=excluded,unfilled=take-len(selected))
@torch.no_grad()
def run(files,recent=(),take=1,diversity=.5,device='cpu',layout_limit=.80,head='auto',fixed_layout=False):
    if not 1<=len(files)<=48 or len(recent)>48:raise ValueError('1-48 renders, up to 48 references')
    check_local(draw=False,art=False,bind=False)
    head,meta,eye,weights,stats=decode_local_head(head)
    dev=device
    encoder=Encoder(dev)
    records=[];looks=[];edges=[]
    for src in [*files,*recent]:
        rgb,inds=decode(src)
        edges.append(structure(rgb))
        d=pack(encoder.encode(rgb))
        feat=F.normalize(feat_look(d,stats).mean(0),dim=0)
        values=eye(d['x'],d['merged'])
        looks.append(feat)
        records.append(dict(index=len(records),path=str(src),frames=inds,per_frame=values.tolist(),quality=float(values.mean())))
    vec=torch.stack(looks);sim=(vec@vec.T).clamp(-1,1).tolist()
    em=torch.stack(edges);geometry=(em@em.T).clamp(-1,1).tolist()
    fused=combine(sim,geometry,meta['style_threshold'],layout_limit,fixed_layout)
    pick=choose([r['quality'] for r in records],fused,len(files),take,1.,diversity)
    for i,r in pick['similar'].items():
        j=r['similar_to']
        r['threshold_ratio']=r.pop('cos')
        r.update(appearance=sim[i][j],layout=geometry[i][j])
    inspect=[[i,j] for i in range(len(files)) for j in range(i+1,len(sim))
             if fused[i][j]<1 and sim[i][j]>=.70]
    return dict(records=records,cosines=sim,layout_cosines=geometry,layout_limit=layout_limit,
        inspect=inspect,history_start=len(files),advisory=True,device=dev,fixed_layout=fixed_layout,
        threshold=meta['style_threshold'],diversity=diversity,head=head,adapter=weights,**pick)
def combine(sim,geometry,threshold,layout_limit,fixed_layout=False):
    if not 0<layout_limit<=1:raise ValueError('layout_limit must be in (0, 1]')
    if fixed_layout:
        return [[value/threshold for value in row] for row in sim]
    return [[max(appearance/threshold,shape/layout_limit) for appearance,shape in zip(x,y,strict=True)]
            for x,y in zip(sim,geometry,strict=True)]
if __name__=='__main__':
    args=json.load(sys.stdin)
    print(json.dumps(run(**args),ensure_ascii=True,allow_nan=False))
