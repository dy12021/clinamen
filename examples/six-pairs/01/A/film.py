"""A film in 300 frames. Run python film.py for the final render."""
from util import *
import time,sys
from pathlib import Path
from galaxy import Galaxy
from sky import Night,points,flare
from sea import Ocean
from whale import Whale
from spray import Waterfall
from rising import Ascension
from currents import Currents

@njit(cache=True)
def tone(scene,lum,soft,veil,grain,n):
    h,w=scene.shape[:2]
    out=np.empty((h,w,3),np.uint8)
    for y in range(h):
        for x in range(w):
            v=1.-.211*(((x-600.)/710.)**2+((y-520.)/790.)**2)**1.69
            k=grain[(y+n*277)%h,(x+n*11)%w]*1.21
            for c in range(3):
                light=(scene[y,x,c]+lum[y,x,c]*.21+soft[y,x,c]*.146+veil[y,x,c]*.12)*v
                if light>152:
                    light=152.+103.*(1.-math.exp(-(light-152.)/103.))
                else:
                    light=light*(.858+.142*light/152.)
                out[y,x,c]=max(0,min(255,int(light+k+.5)))
    return out

def whale_over(im,layer,t):
    x,y,c,a,z=layer
    h,w=a.shape
    frame=im[y:y+h,x:x+w]
    X,Y=grid(w,h)
    surface=tide(t)+.139*z+3.41*np.sin((x+X)*.126+t*4.)+2.83*np.cos((x+X)*.251+t*9.)
    d=surface-(Y+y)
    fade=ss(-6.,2.1,d)
    cool=ss(77.,-3.,d)
    c=blend(c,c*.63+np.array([12.,61.,88.],np.float32)*a[...,None],cool)
    frame*=1.-(a*fade)[...,None]
    frame+=c*fade[...,None]

class Film:
    def __init__(self):
        self.night=Night()
        self.ocean=Ocean()
        self.gal=Galaxy()
        self.stars=Ascension(self.gal)
        self.current=Currents()
        self.whale=Whale()
        self.splash=Waterfall()
        self.grain=rng(970).standard_normal((1200,1200),dtype='f4')
    def render(self,n):
        t=n/30
        im=self.night.render(t)
        im*=1.-.426*ss(4.4,7.74,t)
        self.gal.render(im,t)
        self.ocean.render(im,t)
        whale=None
        if 1.08<t<6.31:whale=self.whale.render(t)
        data=self.splash.sample(t)
        self.splash.render(im,data,False,whale)
        self.stars.render(im,t)
        self.current.render(im,t)
        if whale is not None:
            whale_over(im,whale,t)
            self.splash.render(im,data,True,whale)
        highlights=np.clip(im-121,0,309)
        out=tone(im,glow(highlights,2.85),glow(highlights,9.1),glow(highlights,35),self.grain,n)
        return out

def setup_worker():
    global production
    production=Film()

def one(i):
    image=production.render(i)
    return image.tobytes()

def finish():
    from multiprocessing import get_context
    from subprocess import Popen,PIPE
    keyframes=Path('keyframes')
    keyframes.mkdir(exist_ok=True)
    selected=(0,37,57,78,98,108,129,145,161,179,190,206,226,252,299)
    started=time.perf_counter()
    command=['ffmpeg','-hide_banner','-loglevel','warning','-y','-f','rawvideo','-pixel_format','rgb24',
        '-video_size','1200x1200','-framerate','30','-i','pipe:0','-an',
        '-filter_threads','1','-vf','scale=in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p',
        '-c:v','libx264','-preset','slow','-crf','14','-threads','3','-color_primaries','bt709',
        '-color_trc','bt709','-colorspace','bt709','-color_range','tv','-movflags','+faststart','film.mp4']
    jobs=max(1,int(os.environ.get('FILM_WORKERS','3')))
    with get_context('spawn').Pool(jobs,initializer=setup_worker) as pool, Popen(command,stdin=PIPE) as ff:
        for n,rgb in enumerate(pool.imap(one,range(300))):
            ff.stdin.write(rgb)
            if n in selected:
                save(keyframes/f'{n:03d}.png',np.frombuffer(rgb,np.uint8).reshape(1200,1200,3))
            if n%10==9:print(n+1,'frames',round(time.perf_counter()-started,1),'s',flush=True)
        ff.stdin.close()
        if ff.wait()!=0:raise RuntimeError('ffmpeg failed')

if __name__=='__main__':
    if len(sys.argv)>1:
        a=time.time();f=Film();print('setup',time.time()-a)
        for n in map(int,sys.argv[1:]):
            a=time.time()
            im=f.render(n)
            save('take%03d.png'%n,im)
            print(n,round(time.time()-a,3),flush=True)

    else:
        finish()
