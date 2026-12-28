"""Hand-drawn, deterministic vector underglazes. Coordinates here are in millimetre-like scene units."""
import math, random
from pathlib import Path
import cv2, skia
import numpy as np
from scipy.interpolate import CubicSpline
from math import sin, cos, pi, sqrt, tau
cv2.setNumThreads(1)
S=3
W=1680
CUPH=380
WINGW=464
WINGH=720
BONE='#f6f4eb'
INDIGO='#061955'
BLU='#0a3385'
AZ='#125fbd'
GOLD='#efb454'
PALE='#cee4ef'
INK='#06143d'
def color(c,a=1):
    if isinstance(c,str): c=bytes.fromhex(c.lstrip('#'))
    return skia.Color(*(min(255,max(0,int(k))) for k in c[:3]),min(255,max(0,int(a*255))))
def mix(a,b,t):
    def f(c):return bytes.fromhex(c[1:]) if isinstance(c,str) else c
    return [m+(n-m)*t for m,n in zip(f(a),f(b))]
def solid(c,alpha=1,sw=0):
    kw=dict(AntiAlias=True)
    if isinstance(c,skia.Shader): kw['Shader']=c
    else: kw['Color']=color(c,alpha)
    if sw: kw.update(StrokeWidth=sw,Style=skia.Paint.kStroke_Style,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join)
    return skia.Paint(**kw)
def radial(x,y,r,colors,stops=None,a=1):return skia.GradientShader.MakeRadial((x,y),float(r),[color(c,a) for c in colors],stops)
def linear(p,q,colors,a=1):return skia.GradientShader.MakeLinear([tuple(p),tuple(q)],[color(c,a) for c in colors])
def path(points,closed=False):
    p=skia.Path()
    p.moveTo(*points[0])
    for x in points[1:]: p.lineTo(*x)
    if closed:p.close()
    return p
def cubic(a,b,c,d):
    p=skia.Path()
    p.moveTo(*a);p.cubicTo(*b,*c,*d)
    return p
def ellipse(x,y,rx,ry,c,alpha=1,sw=0):
    can.drawOval(skia.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry),solid(c,alpha,sw))
def line(p,c,w,a=1):
    can.drawPath(p if isinstance(p,skia.Path) else path(p),solid(c,a,w))
def fill(p,c,a=1):
    can.drawPath(p if isinstance(p,skia.Path) else path(p,True),solid(c,a))
def dot(x,y,r,c,a=1):can.drawCircle(x,y,float(r),solid(c,a))
def box(x,y,w,h,c):can.drawRect(skia.Rect.MakeXYWH(x,y,w,h),solid(c))
def leaf(x,y,angle,L,D=1,sm=1):
    """Lanceolate brushstroke in three deposits of cobalt and a single vein."""
    can.save();can.translate(x,y);can.rotate(angle)
    can.scale(L/80,D*L/80)
    bend=random.uniform(-12,12)
    p=cubic((0,0),(19,-14),(49,-18+bend),(80,bend))
    p.cubicTo(55,bend,33,29,-1,0)
    fill(p,linear((0,0),(79,bend),[INDIGO,random.choice([BLU,AZ,'#345e9f']), '#698ec8'],sm))
    line(p,BLU,.76,sm*.95)
    line(cubic((0,0),(18,3),(56,bend-7),(78,bend)),PALE,.95,sm*.95)
    for i in range(8):
        d=random.uniform(7,54)
        y0=3*sin(d/17)+bend*(d/80)
        line(cubic((d,y0),(d+6,y0+2),(d+12,y0+6),(d+15,y0+random.uniform(3,6))),PALE,.61,sm*.47)
    for i in range(9):
        f=random.uniform(.05,.86)
        line(cubic((0,0),(15,-14*f),(51,-16*f+bend),(80,bend)),INK,random.uniform(.17,.76),.25)
    can.restore()
def bloom(x,y,r,ang=0,ys=.91):
    """A many-petalled blue peony. The outer petals are cupped; the stamen is gilded."""
    can.save();can.translate(x,y);can.rotate(ang)
    can.scale(r/100,ys*r/100)
    for id,(size,count,tw,light) in enumerate([(100,10,45,.2),(77,10,41,.04),(54,8,36,.0),(36,7,25,.03),(24,6,17,.03)]):
        can.save();can.rotate(21*id+7)
        for i in range(count):
            can.rotate(360/count)
            can.save();can.rotate(random.uniform(-6,6));can.scale(random.uniform(.85,1.10),random.uniform(.85,1.12))
            L=size;a=tw; b=random.uniform(-.15,.15)*L
            p=cubic((.17*L,0),(.32*L,-.26*a),(.57*L,-1.07*a),(.84*L,-.88*a+b))
            p.cubicTo(.98*L,-.84*a+b,.92*L,-.6*a+b,1.04*L,-.48*a+b)
            p.cubicTo(1.16*L,-.3*a+b,.96*L,-.25*a+b,1.02*L,.02*a+b)
            p.cubicTo(1.13*L,.28*a+b,.94*L,.38*a+b,.92*L,.48*a+b)
            p.cubicTo(.95*L,.77*a+b,.65*L,1.09*a+b,.52*L,.52*a+b)
            p.cubicTo(.47*L,.28*a+b,.26*L,.37*a,.17*L,0)
            dark=random.choice([INDIGO,'#032b73',BLU])
            mid=random.choice([AZ,'#1c4b9b','#0f448f','#3267a9'])
            high=random.choice(['#bad2e5','#eff2ec','#75a3cb','#7babd3'])
            fill(p,linear((.36*L,0),(1.03*L,b),[dark,dark,mid,mix(mid,high,.66),high]))
            line(p,BONE,1.45,.92);line(p,BLU,.56,.87)
            can.save();can.clipPath(p,doAntiAlias=True)
            for k in range(31):
                e=random.uniform(-.9,.9);f=random.uniform(.37,.66);g=random.uniform(.7,1.11)
                vein=cubic((L*f,b*.54+e*.45*a),(.69*L,b*.8+e*.82*a),(.73*L,b*.94+e*.82*a),(g*L,b+e*.84*a))
                line(vein,random.choice([PALE,INDIGO,BLU]),random.uniform(.24,1.18),random.uniform(.13,.69))
            can.restore()
            line(cubic((.57*L,.55*a+b),(.71*L,.77*a+b),(.82*L,.59*a+b),(.91*L,.47*a+b)),BONE,.86,.9)
            can.restore()
        can.restore()
    dot(0,0,16,INDIGO)
    for i in range(36):
        a=i*2.40;f=sqrt(i/36)*24
        x=f*cos(a); y=f*sin(a)
        line([(0,0),(x,y)],GOLD,.61,.73)
        dot(x,y,random.uniform(.8,2.2),random.choice([GOLD,'#ffe195',BONE]))
    can.restore()
def sprig(x,y,l,angle):
    can.save();can.translate(x,y);can.rotate(angle)
    p=cubic((0,0),(l*.36,7),(l*.74,-12),(l,3))
    line(p,BLU,1.75)
    for i in range(7):
        sign=2*(i%2)-1;t=.09+i*.126
        leaf(t*l,2*sin(t*6),sign*random.uniform(25,63),l*random.uniform(.31,.52)*(1.15-.44*t),.76)
    leaf(l,3,2,l*.31,.65)
    can.restore()
def florets(x,y,r):
    for i in range(6):
        a=i*2.4;f=sqrt(i/6)*1.1
        cx=x+f*r*cos(a);cy=y+f*r*sin(a)
        for k in range(5):
            g=k*1.2566
            dot(cx+cos(g)*r*.16,cy+sin(g)*r*.16,r*.13,BLU,.97)
        dot(cx,cy,r*.09,GOLD)
def branch(x,y,angle=0,sc=1):
    can.save();can.translate(x,y);can.rotate(angle);can.scale(sc,sc)
    for v in [((-285,-70),(-108,102),(-73,-160),(251,44)),((-116,-99),(-16,-29),(30,126),(197,53)),((-238,-16),(-186,30),(-81,6),(9,83)),((25,-99),(106,-82),(126,-45),(182,45))]:
        p=cubic(*v)
        line(p,INDIGO,4.1);line(p,GOLD,1.05)
    for xx,yy,a,l in [(-4,-30,19,145),(-60,17,158,118),(106,-20,37,116),(-161,-14,-136,84),(-8,13,40,133),(-35,-2,-131,103),(174,26,-24,110),(-102,9,147,113),(-18,-32,-31,92)]:
        sprig(xx,yy,l,a)
    for v in [(-243,22,46,78),(-156,7,-144,69),(-129,-19,-154,81),(-109,-31,-127,80),(-42,-37,-120,79),(-54,42,106,65),(28,39,72,68),(14,-41,-51,69),(15,-57,-16,67),(130,64,21,54),(156,27,-25,78),(132,-25,-24,78),(-142,35,92,59),(-89,20,139,65),(77,45,-27,59)]:
        leaf(*v)
    for v in [(-237,87,24),(-87,-80,22),(220,-47,20),(68,-79,17),(-296,-29,25),(263,32,20)]:
        florets(*v)
    bloom(-185,31,49,11)
    bloom(154,43,55,38,.81)
    bloom(-33,-5,96,11)
    can.restore()
def underglaze():
    box(0,0,W,CUPH,BONE)
    for x,a in [(280,-2),(840,4),(1400,-3)]:branch(x,181,a,.95)
    # Repeat cloud pendants below the lip, and slender paired cobalt rules.
    box(0,288,W,55,BONE)
    for y,h,c in [(323,19,GOLD),(319.5,4,INDIGO),(318,1,AZ),(316,1,BLU),(291,3,BLU),(289,1.1,GOLD),(287,1,AZ),(40,9,GOLD),(51,1.3,INDIGO),(54.2,.8,BLU),(58,4,BLU),(64,.75,GOLD)]:
        box(0,y,W,h,c)
    for i in range(60):
        x=28*i
        p=cubic((x,318),(x+6,314),(x+7,306),(x+14,301))
        p.cubicTo(x+21,306,x+22,314,x+28,318)
        fill(p,INDIGO)
        line(p,BLU,1.85)
        line(cubic((x,314),(x+5,312),(x+4,301),(x+14,298)),BLU,1.2)
        line(cubic((x+14,298),(x+24,301),(x+23,312),(x+28,314)),BLU,1.2)
        dot(x+14,310,2.55,GOLD);dot(x,299,2.95,AZ); dot(x,299,.95,BONE)
        if i%2==0:
            for d in [-1,1]:line(cubic((x,288),(x+d*3,281),(x+d*12,277),(x+d*19,282)),GOLD,.95)
            dot(x,280,2,GOLD);dot(x,275,1,BLU)
    for y,h,c in [(0,9,GOLD),(9,4,INDIGO),(12,1,GOLD),(13,15,BLU),(29,1,BLU),(31.5,2,INDIGO),(35,2,GOLD)]:box(0,y,W,h,c)
    for i in range(42):
        x=40*i
        line([(x,15),(x+20,24),(x+40,15)],PALE,1.62)
        dot(x,22,1.6,GOLD)
def inner():
    box(0,0,W,CUPH,'#e5eff1')
    box(0,322,W,15,GOLD)
    for y,h,c in [(319,3,INDIGO),(315,.8,AZ),(304,1.6,BLU),(300,1,GOLD),(297,.78,BLU)]:
        box(0,y,W,h,c)
    for i in range(20):
        x=84*i
        p=cubic((x,309),(x+23,300),(x+51,319),(x+84,309))
        line(p,BLU,1.32)
        dot(x,309,2.2,GOLD)
        if i%4==0:
            x+=42
            sprig(x+48,282,70,-151)
            sprig(x+4,271,79,174)
            bloom(x,269,25,11)
def smooth_path(points,step=4):
    p=np.array(points,float)
    rr=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    return CubicSpline(rr,p)(np.linspace(0,rr[-1],max(3,int(rr[-1]/step)+1)))
# key scallops are repeated for the glaze bands and three-dimensional silhouette
EDGE=[
   [(415,241),(403,181),(386,134),(362,86),(332,45),(294,11),(253,-14),(211,-34),(163,-41),(115,-36),(71,-23),(15,-7)],
   [(278,12),(311,-40),(304,-96),(285,-141),(258,-183),(225,-217),(200,-241),(176,-244),(136,-242),(98,-218),(64,-187),(39,-152),(22,-114),(13,-64),(11,-7)]]
TIP=[[(12,11),(21,54),(49,106),(89,152),(154,205),(244,252),(322,282),(381,296),(410,291),(419,275),(415,241)],
     [(11,-7),(63,7),(133,15),(193,22),(235,26),(263,23),(278,12)]]
def outline(kind):
    a=EDGE[kind]
    arr=list(smooth_path(TIP[kind],6)[:-1])
    for i,(p,q) in enumerate(zip(a,a[1:])):
        if kind and i==5:
            arr.extend(smooth_path([p,(216,-246),(208,-279),(192,-319),(179,-334),(179,-303),(192,-268),q],4)[:-1]);continue
        p=np.array(p,float);q=np.array(q,float)
        d=q-p;n=np.array([-d[1],d[0]])/np.linalg.norm(d)
        for t in np.linspace(0,1,8,endpoint=False):arr.append(p+d*t+n*(4.7 if kind else 3.8)*sin(pi*t)**.85)
    if not kind: arr.extend([(15,-7),(11,1)])
    return np.array(arr)[::-1].copy()
def cross_vein(root,end,t,kind,idx):
    x0,y0=root;x,y=end
    d=x-x0;f=y-y0
    u=sin(idx*.29+kind)
    b=(.078 if not kind else .092)*sin(t*pi)*(1.3-u*.6)
    return np.array([x0+d*t-f*b,y0+f*t+d*b])
def spot(x,y,ang,w,h,eye=0):
    can.save();can.translate(x,y);can.rotate(ang)
    if eye:
        for s,c in [(1.19,GOLD),(1.12,INDIGO),(1.07,BONE),(.93,INK),(.76,'#f1a236'),(.64,'#070e24'),(.51,'#001a44')]:
            ellipse(0,0,w*s,h*s,c)
        ellipse(2,-h*.13,.29*w,.34*h,'#46daf2')
        ellipse(.05*w,.22*h,.12*w,.17*h,BONE)
        line(cubic((-w*.57,0),(-.6*w,.66*h),(.56*w,.89*h),(.54*w,.25*h)),GOLD,1.33)
    else:
        p=cubic((-w,0),(-w*.27,-h*1.27),(w,-h*1.38),(w,0))
        p.cubicTo(.82*w,1.23*h,-.24*w,1.37*h,-w,0)
        fill(p,linear((-w,0),(w,0),['#a6d6e5',BONE,'#fff7e6']))
        line(p,GOLD,1.13,.9)
    can.restore()
def wing(kind):
    """Hand-painted panels on the two lobes. Ribs and spots follow scallop landmarks."""
    can.save();can.translate(0,360)
    box(0,-360,WINGW,WINGH,INK)
    o=outline(kind)
    p=path(o,True)
    fill(p,radial(69,9,437,[INK,BLU,'#004198','#071847','#040d2d']))
    line(p,GOLD,9.4);line(p,'#fff3cb',3.05)
    root=(13,6) if not kind else (14,-17)
    ends=EDGE[kind]
    for i in range(len(ends)-1):
        def xy(t,v):
            a=cross_vein(root,ends[i],t,kind,i);b=cross_vein(root,ends[i+1],t,kind,i+1)
            return a+(b-a)*v
        lo=xy(.04,.5);hi=xy(1,.5);dd=hi-lo;L=np.linalg.norm(dd)
        a=math.degrees(math.atan2(dd[1],dd[0]))
        if L<65:continue
        cs=['#071743','#00399a','#1275cb','#41bfdf','#0362c3','#062678',INK] if not kind else ['#061952','#0345b5','#1197ce','#0097ca','#00318c','#071456',INK]
        if (i+kind)%3==2:cs[3]='#96e2e8'
        if not kind and i<3:cs[3]='#2886ce'
        stop=.80+.024*sin(i*1.8)
        # nested pigmented cells, tidy cobalt divisions and hairline striations
        for st,en,amp,c in [(.042,.958,.487,linear(lo,hi,['#070e31','#073d9b','#04226f',INK])),(.068,stop,.452,linear(lo,hi,cs))]:
            ts=np.linspace(0,1,42)
            pos=[xy(st+t*(en-st),.5-(.2+.8*sin(t*pi)**.4)*amp) for t in ts]
            neg=[xy(st+t*(en-st),.5+(.2+.8*sin(t*pi)**.4)*amp) for t in ts[::-1]]
            fill(pos+neg,c)
            line(pos,PALE,.88,.69)
        for j in range(55):
            v=random.uniform(.08,.92)
            st=random.uniform(.16,.67)
            en=min(stop-.04,st+random.uniform(.04,.22))
            if en<st:continue
            line([xy(t,v+sin((t-st)*pi)*.066) for t in np.linspace(st,en,7)],random.choice([PALE,BLU,INK]),random.uniform(.19,.79),random.uniform(.19,.62))
        line([xy(t,.005) for t in np.linspace(.07,.99,21)],INK,2.2)
        line([xy(t,.005) for t in np.linspace(.07,.99,21)],GOLD,.85,.85)
        # Outer ivory crescents, like inlaid pieces.
        width=np.linalg.norm(xy(.9,.04)-xy(.9,.96))
        if L>144:
            spot(*xy(.872,.51),a,min(.046*L,17),width*.28)
            dot(*xy(.944,.5),min(2.6,.08*width),GOLD)
            for k in [-1,1]:
                dot(*xy(.928,.5+.23*k),1.4,BONE)
        if L>200 and (not kind or i not in (3,4,5)):
            spot(*xy(.697,.51),a,min(27,.079*L),width*.28,not kind and i==1)
    if not kind:
        # bone-china field along the sweeping leading edge
        a=np.array(TIP[0],float)
        p=cubic((19,26),(89,199),(337,310),(401,281))
        p.cubicTo(369,269,331,248,308,210)
        p.cubicTo(237,116,120,130,19,26)
        fill(p,linear((25,19),(334,275),[INK,'#5a96c8',PALE,BONE,BONE]))
        line(p,GOLD,2.34)
        can.save();can.clipPath(p,doAntiAlias=True)
        sprig(88,119,156,22);sprig(272,183,109,41)
        leaf(201,152,55,78)
        leaf(292,241,22,76)
        leaf(294,244,11,81)
        bloom(246,210,51,17)
        bloom(157,163,27)
        bloom(361,266,26)
        can.restore()
        line(cubic((19,26),(76,184),(314,299),(401,282)),GOLD,1.18)
        for i in range(11):
            p=np.array([104+25*i,127+21*i-0.84*i*i])
            dot(*p,1.7,GOLD)
    else:
        # additional eyespot, tail flash and sunburst inlay
        spot(171,-160,-46,34,31,1)
        line(cubic((147,-141),(91,-188),(84,-145),(53,-152)),GOLD,1.8)
        line(cubic((145,-134),(90,-165),(94,-135),(66,-139)),PALE,.97)
        for i in range(9):dot(70+7*i,-160-9*sin(i*.27),2.3-i*.12,BONE)
        p=cubic((201,-225),(210,-246),(191,-279),(183,-318))
        p.cubicTo(203,-289,209,-253,218,-228)
        fill(p,linear((198,-316),(212,-228),[GOLD,AZ,'#1dadd3']))
        line(p,GOLD,1.1)
        p=cubic((44,-29),(67,-82),(78,-123),(121,-141))
        p.cubicTo(93,-110,107,-79,90,-64)
        p.cubicTo(75,-48,62,-37,44,-29)
        fill(p,linear((48,-34),(110,-127),[BLU,PALE,BONE]))
        line(p,GOLD,1.58)
        can.save();can.clipPath(p,doAntiAlias=True)
        leaf(105,-127,115,63)
        bloom(79,-78,24,15)
        can.restore()
    can.restore()
def make():
    global can
    files=['cup','well','fore','hind']
    out=[]
    for i,name in enumerate(files):
        cache=Path('cache')/f'{name}.png'
        cache.parent.mkdir(exist_ok=True)
        if not cache.exists() or cache.stat().st_mtime<Path(__file__).stat().st_mtime:
            random.seed(421+i)
            w,h=(W,CUPH) if i<2 else (WINGW,WINGH)
            s=skia.Surface(w*S,h*S)
            can=s.getCanvas()
            can.scale(S,-S);can.translate(0,-h)
            if i==0:underglaze()
            elif i==1:inner()
            else:wing(i-2)
            pix=s.toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)[:,:,:3].copy()
            # barely visible granulation in the fired pigment
            rng=np.random.default_rng(126+i)
            a=rng.normal(0,1,(h*S,w*S)).astype('f')
            a+=cv2.GaussianBlur(a,(0,0),1.95)*2.6
            strength=1.5+4.2*np.clip((pix[:,:,2].astype('f')-pix[:,:,0])*.009,0,1)
            pix=np.clip(pix+(a*strength)[:,:,None],0,255).astype('uint8')
            cv2.imwrite(str(cache),pix[:,:,::-1])
        else:pix=cv2.imread(str(cache))[:,:,::-1].copy()
        out.append(np.ascontiguousarray(pix[::-1]))
    return out
if __name__=='__main__':make()
