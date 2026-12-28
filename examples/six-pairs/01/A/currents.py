"""Unresolved ribbons of fine spray winding toward the galactic centre."""
from util import *
from scipy.interpolate import CubicSpline
from sky import points,flare

class Stream:
    def __init__(self,west):
        q=rng(450+west)
        n=77500
        self.n=n;self.west=west
        if west:
            pts=[(0,403,0),(.12,256,-152),(.26,179,-392),(.4,299,-650),(.54,553,-747),(.71,875,-775),(.82,914,-681),(.94,783,-578),(1,647,-562)]
            birth=q.uniform(2.,3.84,n)
            duration=q.uniform(3.44,4.23,n)
        else:
            pts=[(0,853,0),(.13,1032,-177),(.25,1073,-405),(.37,887,-473),(.5,531,-346),(.62,332,-338),(.74,343,-491),(.88,536,-633),(1,647,-596)]
            birth=q.uniform(4.53,6.29,n)
            duration=q.uniform(2.42,3.08,n)
        tt,xx,yy=map(np.array,zip(*pts))
        self.cx=CubicSpline(tt,xx)
        self.cy=CubicSpline(tt,yy)
        group=q.integers(0,38,n)
        self.born=(birth+q.uniform(-.11,.11,38)[group]).astype('f4')
        self.duration=(duration+q.uniform(-.16,.16,38)[group]).astype('f4')
        self.phase=q.uniform(0.,tau,38)[group].astype('f4')
        self.freq=q.uniform(9.,22.,38)[group].astype('f4')
        self.amplitude=q.uniform(14.,66.,38)[group].astype('f4')
        self.spread=q.normal(0.,29.,38)[group].astype('f4')
        self.r=q.uniform(.85,1.58,n).astype('f4')
        self.power=(q.random(n)**2.2+.11).astype('f4')
        self.power*=q.uniform(.36,1.27,38)[group].astype('f4')
        w=q.exponential(6.3,n)+2.
        self.noise=(q.standard_normal(n)*w).astype('f4')
        self.shift=(q.standard_normal(n)*w).astype('f4')
        self.freq2=q.uniform(2.,11.,n).astype('f4')
        self.ph2=q.random(n).astype('f4')*tau
        self.glint=q.random(n)<.0013
        self.r[self.glint]*=1.62
        self.power[self.glint]*=2.63
        self.warm=blend((255,138,68),(255,227,162),q.random(n))
        self.cold=blend((54,150,251),(143,239,245),q.random(n))
        self.hero=np.flatnonzero(self.glint)
    def render(self,a,t):
        if self.west and (t<1.8 or t>8.33):return
        if not self.west and (t<4.33 or t>9.73):return
        p=sat((t-self.born)/self.duration)
        X=self.cx(p).astype('f4');Y=self.cy(p).astype('f4')
        dx=self.cx(p,1);dy=self.cy(p,1)
        norm=1./np.maximum(1.,np.hypot(dx,dy))
        dx=(dx*norm).astype('f4');dy=(dy*norm).astype('f4')
        phase=self.phase+p*self.freq
        side=(self.spread+self.noise+self.amplitude*np.cos(phase)+np.cos(p*53.+self.phase)*5.)
        side*=.7+.34*np.sin(3.33*p)
        X+=pan(t)-dy*side+dx*self.shift
        Y+=tide(t)+dx*side+dy*self.shift
        k=self.power*(.55+.45*np.cos(self.ph2+t*self.freq2)**2)
        k*=ss(.0,.13,p)*ss(1.,.74,p)
        k*=ss(.12,.38,p)*.22+.33
        k*=1.-.31*ss(.56,.77,p)
        tint=blend(self.cold,self.warm,sat(.25+.52*ss(.13,.62,p)+.41*np.sin(phase+.56)))
        points(a,X,Y,k,tint,self.r)
        for i in self.hero:
            if k[i]>.1:flare(a,X[i],Y[i],k[i]*.54,tint[i],18.*k[i]+4.)

class Currents:
    def __init__(self):
        self.streams=[Stream(True),Stream(False)]
    def render(self,im,t):
        if t<1.8 or t>9.72:return
        a=np.zeros_like(im)
        for ribbon in self.streams:ribbon.render(a,t)
        im+=a+glow(a,5.6)*1.22+glow(a,21.)*1.18
