"""Distant mountain washes and the mirror of the lake."""

from ink import *
import ink
from movement import surface

HORIZON = -179


def sun(cam, f):
    return vec(cam.real + 204 - 0.018 * (cam.real - 500), -776 - 27 * sin(f * 0.023))


def pine(p, h, c, rng):
    lean = rng.uniform(-0.12, 0.12) * h
    top = p + lean - h * 1j
    stroke(p, top, 0.042 * h, c)
    for j in range(7):
        u = 0.13 + j * 0.104
        z = lerp(top, p, u)
        w = h * (0.03 + 0.23 * u) * rng.uniform(0.67, 1.06)
        draw(
            path(
                z - 0.14j * h,
                z - w + 0.024j * h,
                z - w * 0.69 + 0.028j * h,
                z - w * 0.83 + 0.062j * h,
                z + 0.04j * h,
                z + w * 0.71 + 0.05j * h,
                z + w * 0.52 + 0.02j * h,
                z + w,
                z,
            ),
            c,
        )


def ridge(u, i):
    count = (410, 337, 239, 210)[i]
    base = (-520, -447, -361, -272)[i]
    amp = (115, 83, 64, 43)[i]
    theta = u / count + 2.12 * i
    return base + amp * (
        0.72 * sin(theta - 0.65)
        + 0.31 * sin(theta * 2.9 + 0.36)
        + 0.18 * sin(theta * 5.3 + 0.92)
        + 0.09 * sin(theta * 8.1 + 0.24)
        + 0.025 * sin(theta * 25.2)
    )


@lru_cache(4)
def ridge_layer(i):
    # Static ink washes anchored to a slow-moving depth plane.
    old = ink.C
    s = begin(2880, 595, scale=1.12)
    ink.C.translate(890, 755)
    rng = random.Random(152 + i)
    c1, c2 = [("d9a293", "ffd4a6"), ("a78285", "ebbb9b"), ("607d80", "d5ac89"), ("295c66", "a8a585")][i]
    a = range(-890, 1995, 4)
    pts = [vec(x, ridge(x, i) + rng.uniform(-2.7, 2.7)) for x in a]
    contour = spline(pts + [1995 - 146j, -890 - 146j], True)
    draw(contour, lin(1j * ((-580, -484, -452, -326)[i]), -180j, c1, c2))
    if i > 0:
        for j in range(850 if i > 1 else 400):
            x = rng.uniform(-886, 1992)
            y = ridge(x, i)
            h = rng.uniform(5, 21) * (i * 0.45)
            pine(vec(x, y + 5), h, mix(c1, c2, 0.05 + 0.19 * rng.random()), rng)
    clip(contour)
    for j in range(120):
        x = rng.uniform(-890, 1995)
        y = ridge(x, i)
        side = ridge(x + 5, i) - ridge(x - 5, i)
        d = 1 if side > 0 else -1
        p = vec(x, y)
        w = rng.uniform(42, 160)
        draw(
            path(
                p,
                (p + d * w * 0.11 + 46j, p + d * w * 0.9 + 65j, p + d * w + 198j),
                p - d * w * 0.5 + 246j,
                p - 21j,
            ),
            lin(p, p + 189j, alpha("ffecc9", rng.uniform(0.03, 0.14)), alpha("e6d4bb", 0)),
        )
        for _ in range(4):
            q = p + rng.uniform(-20, 20)
            stroke(
                q,
                q + d * w * 0.74 + 137j,
                rng.uniform(1, 4),
                alpha("fed9b2", rng.uniform(0.06, 0.21)),
                rng.uniform(-19, 16),
            )
    if i >= 2:
        for j in range(450):
            x = rng.uniform(-885, 1992)
            p = vec(x, ridge(x, i) + rng.uniform(20, 89))
            pine(p, rng.uniform(13, 44), alpha(c1, rng.uniform(0.22, 0.71)), rng)
    restore()
    rect(
        -890,
        -350,
        2880,
        184,
        lin(
            -350j,
            -182j,
            alpha("ffcb9d", 0),
            alpha("ffd7ac", 0.19 if i < 3 else 0.05),
            alpha("ffd8ae", 0.42 if i < 3 else 0.16),
        ),
    )
    im = image(s)
    ink.C = old
    return im


def draw_sky(f, cam):
    if cam.imag > 414:
        return
    L = cam.real - 805
    p = sun(cam, f)
    rect(L, -1680, 1610, 1690, lin(-1240j, -170j, "499696", "bbd6b8", "ffe9b9", "ffc48e", "ec9272"))
    dot(
        p,
        650,
        rad(
            p,
            650,
            alpha("fffbe0", 0.95),
            alpha("fff4bd", 0.58),
            alpha("ffba71", 0.24),
            alpha("ff8e5c", 0),
        ),
    )
    dot(p, 132, lin(p - 125j, p + 125j, "fffde0", "fff1b0", "ffc361"))
    for r, a in [(141, 0.46), (146, 0.18), (212, 0.11)]:
        dot(p, r, alpha("fffad5", a), 0.91)
    # Horizontal cloud streaks.
    rng = random.Random(783)
    for i in range(25):
        x = rng.uniform(-960, 1000) + cam.real * 0.974 + f * 0.25
        y = rng.uniform(-1244, -478)
        w = rng.uniform(70, 326)
        h = rng.uniform(4, 25)
        c = rng.choice(("fffde8", "fff4cb", "ffdc9e", "ff9e63"))
        for j in range(6):
            off = vec(x + rng.uniform(-w * 0.27, w * 0.27), y + rng.uniform(-h, h))
            stroke(
                off - w * 0.49,
                off + w * rng.uniform(0.42, 1.24),
                rng.uniform(0.75, 16),
                alpha(c, rng.uniform(0.11, 0.41)),
                rng.uniform(-7, 4),
            )
    for i in range(4):
        d = (cam.real - 500) * (0.056, 0.145, 0.235, 0.367)[i]
        paste(ridge_layer(i), cam.real - d - 890, -755, 1 / 1.12, (0.65, 0.78, 0.87, 1)[i])
    # Warm atmospheric perspective pools at the valley floor.
    dot(
        p + 230j,
        407,
        rad(p + 230j, 407, alpha("ffe099", 0.28), alpha("ffe7a5", 0.12), alpha("ffe8a6", 0)),
    )
    rng = random.Random(837)
    for i in range(26):
        x = rng.uniform(-1070, 1330) + cam.real * 0.84 + f * 0.34
        y = rng.uniform(-480, -208)
        w = rng.uniform(93, 382)
        for j in range(4):
            off = vec(x + rng.uniform(-w * 0.5, w * 0.42), y + rng.uniform(-17, 17))
            stroke(
                off - w * 0.62,
                off + w * 0.7,
                rng.uniform(1, 13),
                alpha("ffedc7", rng.uniform(0.08, 0.34)),
                rng.uniform(-5, 6),
            )
    # Far bank.
    rect(L, -200, 1610, 38, lin(-200j, -173j, alpha("ffe0af", 0), alpha("ffdcac", 0.65)))
    line(vec(L, HORIZON), vec(L + 1610, HORIZON), "d5a576", 2)


def river(f, cam):
    if abs(cam.imag + 89) > 696:
        return
    L = cam.real - 800
    rect(
        L,
        HORIZON,
        1600,
        240,
        lin(HORIZON * 1j, 15j, "f8cf9b", "bdc3a0", "6faba0", "4c9c9e", "1d7788", "3d9793"),
    )
    p = sun(cam, f)
    rng = random.Random(724)
    # Long calligraphic glints over reflected hills.
    for i in range(670):
        u = rng.random()
        x = (rng.uniform(-1000, 1000) - cam.real * (0.31 + 0.19 * u) + 1000) % 2000 - 1000 + cam.real
        y = HORIZON + u * 190
        phase = rng.uniform(0, 2 * pi) + f * (0.03 + 0.045 * u)
        w = rng.uniform(13, 236) * (1 - 0.45 * u) * (0.9 + 0.25 * sin(phase))
        c = rng.choice(("306e77", "f6e7b1", "cfedcb", "2b656d", "e8dfaa"))
        a = rng.uniform(0.08, 0.48)
        at = vec(x + 22 * sin(phase * 0.7), y + u * 4 * sin(phase * 0.34))
        stroke(
            at - w * 0.5, at + w * 0.5, rng.uniform(0.6, 4) * (0.62 + u), alpha(c, a), 1.25 * sin(phase)
        )
    # Golden path of the sun.
    for i in range(182):
        y = rng.uniform(-179, 7)
        u = (y + 179) / 186
        phase = rng.uniform(0, 6.28) + f * 0.112
        x = p.real + rng.gauss(0, 48 + u * 91) + 19 * sin(phase)
        w = rng.uniform(6, 93) * (0.92 + 0.68 * sin(phase))
        c = "fffcde" if i % 4 else "ffdd85"
        stroke(
            vec(x - w * 0.5, y),
            vec(x + w * 0.5, y),
            rng.uniform(0.8, 4.4),
            alpha(c, rng.uniform(0.39, 0.97) * (0.65 + 0.35 * cos(phase))),
            1.1 * sin(phase),
        )
    if cam.imag < 160:
        for i in range(16):
            y = rng.uniform(-126, -5)
            x = (rng.uniform(-1000, 1000) - cam.real * 0.84 + 1000) % 2000 - 1000 + cam.real
            z = vec(x + 9 * sin(f * 0.076 + i * 0.85), y + sin(f * 0.12 + i * 0.713))
            oval(z, 24, 2, alpha("dbd9a6", 0.51), 0.7)
            stroke(z - 11, z + 8, 5, "d67732" if i % 3 else "ffbb52", -5)


def haze(f, cam):
    if cam.imag > 485:
        return
    rng = random.Random(321)
    for i in range(156):
        speed = rng.uniform(0.28, 1.13)
        x = (rng.uniform(-1000, 1000) + f * 0.87 - cam.real * speed + 1000) % 2000 - 1000 + cam.real
        y = -1240 + (rng.uniform(0, 1300) + f * speed * 1.03) % 1300
        q = vec(x + 11 * sin(f * 0.04 + i), y)
        r = rng.uniform(0.9, 4.6)
        phase = f * r * 0.019 + i * 0.75
        c = alpha("ffedb0" if i % 3 else "fffde4", (0.52 + 0.36 * sin(phase)) * step(12, -40, y))
        dot(q, r, c)
        if i % 9 == 0:
            dot(q, r * 4, rad(q, r * 4, alpha("ffefbd", 0.16), alpha("fff2bf", 0)))
