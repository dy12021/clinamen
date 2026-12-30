"""Execute only project animation code the author has reviewed. Source prompt text stays inert."""
import base64
import html
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2
import numpy as np
from playwright.sync_api import sync_playwright,Error as BrowserError
from .job import BASE,digest,dump,load_job,read,require,save,safe_file
from .bridge import project_key

def make_player(job,spec):
    def resource(p):
        return (BASE/p).read_text('utf8')
    src=safe_file(job,'scene.js').read_text('utf-8-sig')
    require('Replace the starter with' not in src,'先实现 scene.js 的 draw(g,f)。')
    require(not re.search(r'</script\b',src,re.I),'scene.js 内不允许 HTML 结束标签。')
    kind=read(job/'selected.json')
    spec=dict(spec,shots=[dict(q,whole_direction=bool(s.get('frame_direction')))
                          for q,s in zip(spec['shots'],kind['shots'],strict=True)])
    title=spec.get('title') or read(job/'brief.json')['brief'][:42]
    label=kind.get('design',{}).get('technique') or kind['style'][:32]
    packed=dump(spec).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    pieces=dict(TITLE=html.escape(title),LOOK=html.escape(label),LIB=resource('geometry.js')+'\n'+resource('primitives.js'),
                SPEC=packed,SCENE=src,PLAYER=resource('player.js'))
    markup=re.sub(r'@@([A-Z]+)@@',lambda m:pieces[m.group(1)],resource('player.html'))
    dest=safe_file(job,'index.html')
    dest.write_text(markup,encoding='utf8')
    return dest,digest(dest.read_bytes())

@contextmanager
def browser(path):
    with sync_playwright() as pw:
        app=pw.chromium.launch(headless=True,args=['--disable-gpu','--disable-accelerated-2d-canvas',
                                                  '--disable-background-networking'])
        try:
            pg=app.new_page(viewport={'width':1100,'height':780},offline=True)
            failures=[]
            pg.on('pageerror',lambda ex:failures.append(str(ex)))
            pg.route('**/*',lambda r:r.continue_() if r.request.url==path.as_uri() else r.abort())
            pg.add_init_script('window.__batch=true')
            pg.goto(path.as_uri())
            pg.evaluate('document.fonts.ready')
            if failures:raise RuntimeError('\n'.join(failures))
            require(pg.evaluate("typeof window.clinamen==='object'"),'加载绘制程序失败，检查 scene.js 和控制台。')
            yield pg
            if failures:raise RuntimeError('\n'.join(failures))
        except BrowserError as e:
            raise RuntimeError('浏览器绘制失败。'+str(e)[:1500]) from e
        finally:
            app.close()

def encode(img,name):
    name=safe_file(Path(name).parent,Path(name).name)
    ext=name.suffix.lower()
    ok,data=cv2.imencode(ext,img,[cv2.IMWRITE_JPEG_QUALITY,94] if ext=='.jpg' else [])
    require(ok,'保存画面失败')
    name.write_bytes(data.tobytes())

def snap(pg,frame,**kwargs):
    data=pg.evaluate('([i,opt])=>window.clinamen.snap(i,opt)',[frame,kwargs])
    img=cv2.imdecode(np.frombuffer(base64.b64decode(data['pixels']),np.uint8),cv2.IMREAD_COLOR)
    require(img is not None,f'第 {frame} 帧读取失败')
    return data['info'],img

def crop(img,box):
    h,w=img.shape[:2]
    x,y,a,b=box
    out=img[math.floor(y*h):math.ceil((y+b)*h),math.floor(x*w):math.ceil((x+a)*w)]
    require(out.size>0,'检查框小于一个像素')
    return out

def metric(img,key,hex_color=None):
    if key=='color':
        color=np.array([int(hex_color[i:i+2],16) for i in (5,3,1)],np.float32)
        d2=np.sum((img.astype(np.float32)-color)**2,axis=-1)
        return float(np.mean(np.exp(-d2/(2*26**2))))
    gray=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
    if key=='luma':return float(gray.mean()/255)
    if key=='edge':
        return float(np.mean(cv2.magnitude(cv2.Sobel(gray,cv2.CV_32F,1,0),cv2.Sobel(gray,cv2.CV_32F,0,1)))/255)
    raise ValueError('unknown metric '+key)

def delta(a,b):
    d=cv2.absdiff(a,b)
    return dict(fraction=float((np.max(d,axis=2)>=10).mean()),mean=float(d.mean()),peak=int(d.max()))

def frame_change(a,b):
    """Scale-normalized edge displacement, alongside full-color change. No aesthetic score."""
    x,y=[cv2.resize(im,(384,256),interpolation=cv2.INTER_AREA) for im in (a,b)]
    kernel=np.ones((3,3),np.uint8)
    def edges(im):
        gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
        return cv2.Canny(cv2.GaussianBlur(gray,(5,5),1.1),32,84)
    e,f=edges(x),edges(y)
    novel=((e>0)&(cv2.dilate(f,kernel)==0))|((f>0)&(cv2.dilate(e,kernel)==0))
    tiles=novel.reshape(4,64,6,64).mean(axis=(1,3))
    return dict(**delta(a,b),edge_fraction=float(novel.mean()),tiles=int((tiles>=.003).sum()),total_tiles=24)

def inspect_pattern(a,b,kind):
    # Isolate the actual changed pixels. Smooth shallow antialiasing cracks, ignore isolated paper fibres.
    mask=(np.max(cv2.absdiff(a,b),axis=2)>=10).astype(np.uint8)*255
    w=a.shape[1]
    kernel=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3))
    mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,kernel)
    n,labels,stats,_=cv2.connectedComponentsWithStats(mask,8)
    surviving=[i for i in range(1,n) if stats[i,cv2.CC_STAT_AREA]>=max(5,mask.size*.00012)]
    solid=np.isin(labels,surviving)
    count=len(surviving)
    if kind=='crests' and count:
        y,x=np.where(solid)
        top=y.min();bottom=y.max()
        # Count distinct runs above more than one horizontal cut through the upper silhouette.
        # Shallow dents that disappear under smoothing are not independent peaks.
        ys=np.argmax(solid,axis=0).astype(np.float32)
        ys[~solid.any(axis=0)]=bottom+1
        trace=cv2.GaussianBlur(ys[None,:],(0,0),max(1.,w*.003))[0]
        totals=[]
        for q in (.32,.4,.5):
            runs=trace<(top+q*(bottom-top))
            ends=np.flatnonzero(np.diff(np.r_[False,runs,False])).reshape(-1,2)
            totals.append(sum(int(end-start>=max(2,w*.009)) for start,end in ends))
        count=int(np.median(totals))
    return count,solid.astype(np.uint8)*255

def board(rows,labels,path,thumb=348):
    data=[]
    width=len(labels)*(thumb+6)+6
    for line in rows:
        h=min(round(thumb*1.34),max(118,round(line[0][1].shape[0]*thumb/line[0][1].shape[1])))
        strip=np.full((h+38,width,3),(33,31,24),np.uint8)
        for i,(name,img) in enumerate(line):
            x=6+(thumb+6)*i
            factor=min(thumb/img.shape[1],h/img.shape[0])
            dims=(max(1,round(img.shape[1]*factor)),max(1,round(img.shape[0]*factor)))
            fits=cv2.resize(img,dims,interpolation=cv2.INTER_AREA if factor<1 else cv2.INTER_LINEAR)
            left=x+(thumb-fits.shape[1])//2;top=(h-fits.shape[0])//2+30
            strip[top:top+fits.shape[0],left:left+fits.shape[1]]=fits
            cv2.putText(strip,name,(x+4,20),cv2.FONT_HERSHEY_SIMPLEX,.46,(212,229,227),1,cv2.LINE_AA)
        data.append(strip)
    encode(np.concatenate(data,axis=0),path)

def point(pct,c):
    z=pct*4;k=min(3,int(z))
    t=(c['percent'][k]*(1-(z-k))+c['percent'][k+1]*(z-k))/100
    return c['range'][0]*(1-t)+c['range'][1]*t

def assess(v,name,fatal,warn):
    if v['fraction']==0 or v['mean']<.0001:fatal.append(name+'未产生可见像素差，检查是否绘制、被后层遮挡或选错了局部。')
    elif v['fraction']<.0015 or v['mean']<.035:warn.append(name+'影响面积很小，请对照检查框与正常观看尺寸。')

def proof(pg,spec,folder,token,sample_width):
    require(type(sample_width)==int and 160<=sample_width<=8192,'检查宽度需介于 160 和 8192 之间。')
    w,h=spec['width'],spec['height']
    scale=min(sample_width/w,1,1728/max(w,h))
    pg.evaluate('s=>window.clinamen.preview(s)',scale)
    labels=['original','without','low','high']
    stories=[];tests=[];shots=[];start=0;world=[]
    selected=read(folder.parent/'selected.json')['shots']
    errors=[];warns=[];previous=None
    for k,q in enumerate(spec['shots']):
        tag=f'第 {k+1} 镜 '
        fatal=[];warn=[]
        frames=q['frames'];p=q['probe'];c=q['control']
        def at(u):return start+round(u*(frames-1))
        anchor=at(p['at'])
        info,img=snap(pg,anchor)
        _,removed=snap(pg,anchor,mute=True)
        if info['signatureCalls']==0:fatal.append('没有在选定时刻调用 f.signature。')
        def roi(im):return crop(im,p['box'])
        a=delta(roi(img),roi(removed))
        assess(a,'标志层',fatal,warn)
        if a['fraction']>.94:warn.append('关掉标志层后几乎整个区域都变了。核对是否误把底图放进了标志层。')
        result=dict(shot=k,frame=anchor,signature=a,driver=info,box=p['box'])
        result['signature_full']=delta(img,removed)
        if selected[k].get('frame_direction'):
            rows=[];samples=[]
            for num in [at(.2),at(.5),at(.8)]:
                normal_info,normal=snap(pg,num)
                plain_info,plain=snap(pg,num,plain=True)
                if normal_info['input']!=plain_info['input']:fatal.append('整幅对照改变了动作驱动量。')
                change=frame_change(normal,plain)
                samples.append(dict(frame=num,**change))
                rows.extend([(f'{k+1:02d}  F{num}  normal',normal),(f'F{num}  plain',plain)])
            world.append(rows)
            result['whole_frame']=samples
            if all(s['peak']==0 for s in samples):
                fatal.append('整幅画法开关无差异。用 f.plain 保留同帧动作和场景，关掉主体与环境的画法。')
            elif sum(s['tiles']>=6 and s['fraction']>=.05 for s in samples)<2:
                warn.append('多数帧的形状变化集中在局部或只有颜色差异。对照 whole.jpg 检查大轮廓与背景。')
        low=high=img
        if c:
            lo=c['percent'].index(min(c['percent']))/4
            hi=c['percent'].index(max(c['percent']))/4
            la,low=snap(pg,anchor,force=lo);ha,high=snap(pg,anchor,force=hi)
            if abs(la['input']-ha['input'])>1e-7:fatal.append('绘制测量与输出互相反馈，同一帧不支持独立对照。')
            effect=delta(roi(low),roi(high))
            result['link']=dict(delta=effect,low_value=la['value'],high_value=ha['value'])
            assess(effect,'控制量',fatal,warn)
            if p['metric']!='difference':
                key=spec['look']['palette'].get(p.get('key'))
                m1=metric(roi(low),p['metric'],key);m2=metric(roi(high),p['metric'],key)
                ok=(m2-m1)*(1 if p['sense']=='more' else -1)>1.e-7
                result['link'].update(metric=p['metric'],low_score=m1,high_score=m2,sense=p['sense'],correct=ok)
                if not ok:fatal.append('指定的强弱方向与实际像素相反或没有变化，检查映射、叠层与局部框。')
                if ok:
                    samples_by_value={la['value']:m1,ha['value']:m2}
                    for j in range(5):
                        if any(abs(point(j/4,c)-old)<1e-8 for old in samples_by_value):continue
                        mid,im=snap(pg,anchor,force=j/4)
                        samples_by_value[mid['value']]=metric(roi(im),p['metric'],key)
                    ordered=sorted(samples_by_value.items())
                    result['link']['response']=[{'value':v,'score':s} for v,s in ordered]
                    sign=1 if p['sense']=='more' else -1
                    if any((b[1]-a[1])*sign<-.09*abs(m1-m2) for a,b in zip(ordered,ordered[1:])):
                        warn.append('属性端点方向正确，但中间档位出现回退。核对遮挡、取样框和非线性映射。')
        if p.get('contained'):
            mask_info,mask=snap(pg,anchor,target=True)
            inside=mask[:,:,2]>64
            area=float(inside.mean())
            if not mask_info.get('targets') or not inside.any():
                fatal.append('未提供可见的承载面。请在实际绘制坐标下调用 f.target(path)。')
            if area>.97:warn.append('目标轮廓几乎覆盖整张画布。请检查这是否符合实际承载面的面积。')
            halo=cv2.dilate(inside.astype(np.uint8),np.ones((3,3),np.uint8))>0
            measurements={}
            for label,pair in [('signature',(img,removed)),('link',(low,high))]:
                if label=='link' and not c:continue
                effect=np.max(cv2.absdiff(*pair),axis=2)>=10
                outside=effect & ~halo
                fraction=float(outside.sum()/max(1,effect.sum()))
                measurements[label]={'outside':int(outside.sum()),'affected':int(effect.sum()),'fraction':fraction}
                if fraction>.01 and outside.sum()>2:
                    fatal.append(f'{label} 有 {fraction:.1%} 的有效变化落在承载面以外，修正坐标、投影与裁切。')
            result['containment']={'area':area,'effects':measurements}
        if p.get('key'):
            key=spec['look']['palette'][p['key']]
            score=max(metric(roi(a),'color',key) for a in [img,low,high])
            result['key_presence']=score
            if score<.0001:fatal.append('目标位置未发现指定颜料，检查颜色角色、透明度或取样位置。')
        if 'pattern' in p:
            check=p['pattern'];num=at(check['at'])
            _,normal=snap(pg,num);_,bare=snap(pg,num,omitMarks=True)
            count,sil=inspect_pattern(normal,bare,check['kind'])
            outfile=f'pattern-{k+1:02d}.png'
            encode(sil,folder/outfile)
            result['pattern']=dict(check,observed=count,mask=outfile,frame=num)
            if count!=check['count']:
                fatal.append(f"第 {num} 帧轮廓数不符，期望 {check['count']}，实测 {count}。对照实际的差异蒙版。")
        result['milestones']=[]
        for mark in q.get('milestones',[]):
            num=at(mark['at'])
            _,im=snap(pg,num)
            sample=crop(im,mark['box'])
            if mark['metric']=='motion':
                _,ref=snap(pg,at(mark['from']))
                score=delta(sample,crop(ref,mark['box']))['fraction']
            else:
                score=metric(sample,mark['metric'],spec['look']['palette'].get(mark.get('key')))
            passed=mark.get('min',0)<=score<=mark.get('max',float('inf'))
            result['milestones'].append(dict(mark,frame=num,score=score,passed=passed))
            if not passed:fatal.append(f'第 {num} 帧事件不符，{mark["expect"]}，实测 {score:.6f}。')
        moments=[0,.24,.50,.76,1]
        wanted=[at(t) for t in moments]
        samples=sorted(set([*wanted,*[at(i/10) for i in range(11)]]))
        prev=None;first=None;thumbs={};times=[];diffs=[];values=[]
        for fno in samples:
            step,frame=snap(pg,fno)
            if fno in wanted:thumbs[fno]=frame
            if prev is not None:diffs.append(delta(prev,frame)['mean'])
            if first is None:first=frame
            prev=frame
            if c:
                values.append(step['input'])
                if abs(step['value']-point(step['input'],c))>1e-6:fatal.append('插值计算不一致。')
            times.append(step)
        again,back=snap(pg,anchor)
        repeat=delta(img,back);result['replay']=repeat
        if repeat['peak'] or again!=info:fatal.append('倒序回到同一帧时像素或控制量变化。检查随机数、状态累积及缓存。')
        if previous is not None:
            result['join']=delta(previous,first)
            if q.get('continuous') and result['join']['mean']>max(5,2.2*np.median(diffs)):
                warn.append('连续镜头交界变化显著。检查前后位置、画幅与时间轴。')
        if values and max(values)-min(values)<.003:warn.append('动作量在抽帧中几乎不变。检查是否用常数代替实际驱动。')
        if max(diffs,default=0)<.04 and not q.get('hold'):warn.append('抽样时画面几乎静止。')
        previous=prev
        result.update(samples=times,motion_mae=diffs,errors=fatal,warnings=warn)
        errors += [tag+s for s in fatal];warns += [tag+s for s in warn]
        stories.append([(f'{k+1:02d}   F {i:04d}   {i/spec["fps"]:.2f}s',thumbs[i]) for i in wanted])
        tests.append([(f'{k+1:02d}   {lab}    F {anchor}',roi(v)) for lab,v in zip(labels,[img,removed,low,high])])
        shots.append(result);start+=frames
    board(stories,moments,folder/'frames.jpg',278)
    board(tests,labels,folder/'style.jpg',346)
    report=dict(pass_checks=not errors,errors=errors,warnings=warns,hash=token,
                scale=scale,frames=spec['frames'],shots=shots)
    report['project_key']=project_key(folder.parent)
    report['images']={k:digest(safe_file(folder,k).read_bytes()) for k in ('frames.jpg','style.jpg')}
    if world:
        board(world,range(6),safe_file(folder,'whole.jpg'),244)
        report['images']['whole.jpg']=digest(safe_file(folder,'whole.jpg').read_bytes())
    save(safe_file(folder,'checks.json'),report)
    return report

def local_media(path):
    result=subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)])
    return json.loads(result)

def render(pg,job,folder,spec,token,name,audio):
    require(name.lower().endswith('.mp4') and re.fullmatch(r'[\w .-]+',name) and Path(name).name==name,
            '使用工程目录内的 MP4 文件名。')
    path=safe_file(job,name)
    require(shutil.which('ffmpeg') and shutil.which('ffprobe'),'需要本机 ffmpeg 和 ffprobe')
    if audio:
        audio=audio.expanduser().resolve(strict=True)
        require(audio!=path and audio.is_file() and any(s['codec_type']=='audio' for s in local_media(audio)['streams']),
                '--audio 应为有权限使用的本地音频文件')
    count=spec['frames'];fps=spec['fps'];duration=count/fps
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y','-framerate',str(fps),
         '-f','image2pipe','-vcodec','mjpeg','-i','pipe:0']
    if audio:cmd+=['-i',str(audio),'-map','0:v:0','-map','1:a:0','-af',f'apad,atrim=end={duration}',
                   '-c:a','aac','-b:a','192k']
    else:cmd+=['-an']
    cmd+=['-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','6',
          '-crf','15','-preset','fast','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
          '-color_range','tv','-movflags','+faststart']
    pg.evaluate("()=>window.clinamen.preview(1)")
    begin=time.monotonic()
    with TemporaryDirectory(dir=job,prefix='.render-') as td:
        temp=Path(td)/'candidate.mp4'
        with (Path(td)/'ff.log').open('w+b') as log:
            with subprocess.Popen(cmd+[str(temp)],stdin=subprocess.PIPE,stderr=log) as proc:
                try:
                    for i in range(count):
                        d=pg.evaluate('k=>window.clinamen.jpeg(k)',i)
                        proc.stdin.write(base64.b64decode(d['pixels']))
                        if not i%max(fps*4,24):print(f'{i} / {count} frames',file=sys.stderr,flush=True)
                except BrokenPipeError:pass
            if proc.returncode:
                log.seek(0);raise RuntimeError(log.read().decode('utf8','replace')[-1200:])
        meta=local_media(temp)
        video=next(s for s in meta['streams'] if s['codec_type']=='video')
        sound=next((s for s in meta['streams'] if s['codec_type']=='audio'),None)
        require(int(video['nb_frames'])==count and abs(float(video['duration'])-duration)<.002,'编码帧数或时长与工程不符。')
        require((video['width'],video['height'])==(spec['width'],spec['height']),'编码尺寸与工程不符。')
        require(bool(audio)==bool(sound),'输出音轨数量与请求不符。')
        if sound:require(abs(float(sound['duration'])-duration)<.06,'混音长度不符。')
        subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(temp),'-f','null','-'],check=True)
        cap=cv2.VideoCapture(str(temp));indices=[round((count-1)*i/7) for i in range(8)]
        total=0;holds=0;worst=0;prev=None;stills={};motion=[]
        try:
            while True:
                ok,img=cap.read()
                if not ok:break
                if total in indices:stills[total]=cv2.resize(img,(512,round(512*img.shape[0]/img.shape[1])),interpolation=cv2.INTER_AREA)
                mini=cv2.resize(img,(240,136),interpolation=cv2.INTER_AREA)
                if prev is not None:
                    z=float(cv2.absdiff(prev,mini).mean());motion.append(z)
                    holds=holds+1 if z<.12 else 0;worst=max(worst,holds)
                prev=mini;total+=1
        finally:cap.release()
        require(total==count,'解码帧数不合。')
        samples=[(f'F {i}  {i/fps:.2f}s',stills[i]) for i in indices]
        board([samples[:4],samples[4:]],['']*4,folder/'decoded.jpg',334)
        summary=dict(file=name,hash=token,codec=video['codec_name'],width=video['width'],height=video['height'],
            frames=total,fps=fps,seconds=duration,audio=bool(sound),maximum_still_seconds=worst/fps,
            median_frame_mae=float(np.median(motion)),render_elapsed_s=round(time.monotonic()-begin,2),
            sha256=digest(temp.read_bytes()))
        if path.exists() and digest(path.read_bytes())!=summary['sha256']:
            previous=safe_file(job,'previous-'+digest(path.read_bytes())[:16]+'.mp4')
            if not previous.exists():shutil.copy2(path,previous)
            require(digest(previous.read_bytes())==digest(path.read_bytes()),'旧版本备份校验未通过')
        temp.replace(path)
        save(safe_file(folder,'export.json'),summary)
    return summary

def run(job,command,sample_width=864,name='film.mp4',audio=None,frame=None):
    job=Path(job).resolve()
    spec=load_job(job)
    review=safe_file(job,'review');review.mkdir(exist_ok=True)
    identity=project_key(job)
    state=safe_file(review,'run.json')
    completed=False
    try:
        page,token=make_player(job,spec)
        with browser(page) as pg:
            if command=='still':
                require(type(frame)==int and 0<=frame<spec['frames'],'无效帧号')
                info,img=snap(pg,frame)
                dest=safe_file(review,f'frame-{frame:05d}.png');encode(img,dest)
                return dict(still=str(dest),info=info)
            result=proof(pg,spec,review,token,sample_width)
            require(identity==project_key(job),'检查期间源文件改变，须重新 proof。')
            completed=True
            save(state,dict(project_key=identity,drawn=True))
            info=dict(html=str(page),review=str(review),checks=result['pass_checks'],warnings=result['warnings'])
            if result['errors']:
                raise RuntimeError('画法验收未通过。'+str(review/'checks.json')+'\n'+'\n'.join(result['errors']))
            if command=='render':info['render']=render(pg,job,review,spec,token,name,audio)
            return info
    except (RuntimeError,ValueError,BrowserError) as e:
        if command!='still' and not completed:
            msg=str(e).replace(job.as_uri(),'[project]').replace(str(job),'[project]')[:1600]
            save(state,dict(project_key=identity,drawn=False,error=msg))
        raise
