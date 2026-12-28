"""Shorthand for cubic paths, wash gradients and articulated feather shapes."""

import skia
from math import pi, sqrt, sin, cos, atan2, exp, radians, degrees, hypot
import random
from functools import lru_cache
import numpy as np
import cv2

cv2.setNumThreads(1)
C = None


def canvas(s):
    global C
    C = s.getCanvas()
    return C


def clamp(x, a=0, b=1):
    return min(b, max(a, x))


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def step(a, b, t):
    return smooth((t - a) / (b - a))


def gauss(t, center, width):
    return exp(-(((t - center) / width) ** 2))


def vec(x=0, y=0):
    return complex(x, y)


def xy(z):
    return (z.real, z.imag)


def unit(angle):
    a = radians(angle)
    return complex(cos(a), sin(a))


def norm(z):
    return z / max(0.0001, abs(z))


def degree(z):
    return degrees(atan2(z.imag, z.real))


def bz(p0, p1, p2, p3, t):
    s = 1 - t
    return s * s * s * p0 + 3 * s * s * t * p1 + 3 * s * t * t * p2 + t * t * t * p3


def qz(p0, p1, p2, t):
    return p0 * (1 - t) ** 2 + 2 * t * (1 - t) * p1 + t * t * p2


def chain(pts, u):
    h = clamp(u) * (len(pts) - 1)
    i = min(int(h), len(pts) - 2)
    return lerp(pts[i], pts[i + 1], h - i)


def key(t, keys):
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    for i in range(len(keys) - 1):
        a, b = keys[i : i + 2]
        if a[0] <= t <= b[0]:
            before = keys[max(0, i - 1)]
            after = keys[min(len(keys) - 1, i + 2)]
            dt = b[0] - a[0]
            m1 = (b[1] - before[1]) / (b[0] - before[0])
            m2 = (after[1] - a[1]) / (after[0] - a[0])
            if (a[1] - before[1]) * (b[1] - a[1]) < 0:
                m1 = 0
            if (after[1] - b[1]) * (b[1] - a[1]) < 0:
                m2 = 0
            return bz(a[1], a[1] + dt * m1 / 3, b[1] - dt * m2 / 3, b[1], (t - a[0]) / dt)


@lru_cache(None)
def color(c):
    if isinstance(c, int):
        return c
    return int(c, 16) + (0xFF000000 if len(c) == 6 else 0)


def alpha(c, a):
    return (color(c) & 0xFFFFFF) | (round(255 * clamp(a)) << 24)


def mix(a, b, k):
    a = color(a)
    b = color(b)
    k = clamp(k)
    return sum(round(lerp((a >> i) & 255, (b >> i) & 255, k)) << i for i in (0, 8, 16, 24))


def lin(a, b, *colors):
    if isinstance(a, complex) or isinstance(a, (int, float)):
        a = xy(a)
    if isinstance(b, complex) or isinstance(b, (int, float)):
        b = xy(b)
    return skia.GradientShader.MakeLinear([a, b], [color(c) for c in colors])


def rad(z, r, *colors):
    return skia.GradientShader.MakeRadial(xy(z), max(0.001, r), [color(c) for c in colors])


@lru_cache(2048)
def solid(c, w=0):
    return setpen(skia.Paint(Color=color(c), AntiAlias=True), w)


def setpen(p, w):
    if w:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


def pen(c, w=0):
    if isinstance(c, skia.Shader):
        p = skia.Paint(AntiAlias=True)
        p.setShader(c)
        return setpen(p, w)
    if isinstance(c, skia.Paint):
        return c
    return solid(c, w)


def draw(p, c, w=0):
    C.drawPath(p, pen(c, w))
    return p


def save(z=0, a=0, s=1, sy=None):
    C.save()
    if z:
        C.translate(*xy(z))
    if a:
        C.rotate(a)
    if s != 1 or sy != None:
        C.scale(s, s if sy == None else sy)


def restore():
    C.restore()


def clip(p):
    C.save()
    C.clipPath(p, doAntiAlias=True)


def start(z):
    return skia.Path().moveTo(*xy(z))


def poly(pts, close=True):
    if not pts:
        return skia.Path()
    p = start(pts[0])
    for z in pts[1:]:
        p.lineTo(*xy(z))
    if close:
        p.close()
    return p


def spline(pts, close=False):
    p = start(pts[0])
    for i in range(1, len(pts) - 1):
        p.quadTo(*xy(pts[i]), *xy((pts[i] + pts[i + 1]) / 2))
    p.lineTo(*xy(pts[-1]))
    if close:
        p.close()
    return p


def curve(a, b, d, e):
    return start(a).cubicTo(*xy(b), *xy(d), *xy(e))


def quad(a, b, d):
    return start(a).quadTo(*xy(b), *xy(d))


def line(a, b, c, w=1):
    C.drawLine(*xy(a), *xy(b), pen(c, w))


def oval(z, w, h, c, stroke=0):
    C.drawOval(skia.Rect.MakeXYWH(z.real - w, z.imag - h, w * 2, h * 2), pen(c, stroke))


def dot(z, r, c, w=0):
    if r > 0:
        C.drawCircle(*xy(z), r, pen(c, w))


def bean(z, w, h, a, c, stroke=0):
    save(z, a)
    oval(0, w, h, c, stroke)
    restore()


def rect(x, y, w, h, c):
    C.drawRect(skia.Rect.MakeXYWH(x, y, w, h), pen(c))


def stroke(a, b, w, c, bend=0, k=0.5):
    d = b - a
    v = norm(d) * 1j
    mid = a + d * k + v * bend
    return draw(quad(a, mid + v * w, b).quadTo(*xy(mid - v * w), *xy(a)).close(), c)


def lens(a, m, b, w, c):
    v = norm(b - a) * 1j * w
    return draw(quad(a, m + v, b).quadTo(*xy(m - v), *xy(a)).close(), c)


def path(*pts):
    p = start(pts[0])
    for t in pts[1:]:
        if isinstance(t, (complex, float, int)):
            p.lineTo(*xy(t))
        elif len(t) == 2:
            p.quadTo(*xy(t[0]), *xy(t[1]))
        elif len(t) == 3:
            p.cubicTo(*xy(t[0]), *xy(t[1]), *xy(t[2]))
    return p.close()


def png(surface, file):
    surface.makeImageSnapshot().save(str(file), skia.kPNG)


def image(surface):
    return surface.makeImageSnapshot()


def paste(im, x, y, s=1, opacity=1):
    p = skia.Paint(Alphaf=opacity, AntiAlias=True)
    C.drawImageRect(
        im,
        skia.Rect.MakeXYWH(x, y, s * im.width(), s * im.height()),
        skia.SamplingOptions(skia.FilterMode.kLinear),
        p,
    )


def begin(w, h=0, bg=0, scale=1):
    s = skia.Surface(int(w * scale), int((h or w) * scale))
    c = canvas(s)
    c.clear(color(bg))
    c.scale(scale, scale)
    return s
