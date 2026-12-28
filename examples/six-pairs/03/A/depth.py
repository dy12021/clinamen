"""The sunken bank. All coordinates share the upper bank's metre scale."""

from ink import *
from movement import surface
import ink


def level(x, f):
    v = surface(x, f)
    for xc, t in ((1202, 93), (2376, 191)):
        dt = f - t
        if dt < 0 or dt > 80:
            continue
        r = abs(x - xc)
        v += (
            sin((r - 12 * dt) * 0.046)
            * step(0, 9, dt)
            * step(76, 28, dt)
            * exp(-(((r - 11 * dt) / 169) ** 2))
            * 15
        )
    return v


def waterline(f, cam, lower=True):
    a = cam.real - 755
    p = [vec(x, level(x, f)) for x in (a + 6 * i for i in range(254))]
    return spline(p + ([a + 1518 + 1400j, a + 1400j] if lower else []), lower)


def grass(base, h, colour, rng, f, near=0):
    drift = sin(0.012 * base.real + 0.034 * f)
    for i in range(8):
        z = base + rng.uniform(-46, 46)
        length = h * rng.uniform(0.42, 1.16)
        w = length * rng.uniform(0.04, 0.106)
        top = z + vec(length * (rng.uniform(-0.64, 0.57) + drift * 0.13), -length)
        mid = lerp(z, top, 0.34) + length * rng.uniform(-0.29, 0.23)
        mid2 = lerp(z, top, 0.76) + length * rng.uniform(-0.18, 0.15)
        col = mix(colour, "a0d880", rng.uniform(0.07, 0.28)) if near else colour
        blade = path(
            z - w * 0.31, (mid - w, mid2 - w * 0.52, top), (mid2 + w * 0.76, mid + w * 0.58, z + w * 0.23)
        )
        draw(blade, lin(z, top, colour, col))
        if near:
            draw(curve(z, mid, mid2, top), alpha("7ab789", 0.27), 1.14)
            draw(curve(z - w * 0.31, mid - w, mid2 - w * 0.52, top), alpha("abd892", 0.34), 1.5)


def stalk(base, h, colour, rng, f, near=False):
    d = vec(h * (rng.uniform(-0.36, 0.46) + 0.09 * sin(0.02 * base.real + 0.044 * f)), -h)
    c = base + d * 0.39 - h * 0.14
    m = base + d * 0.72 + h * 0.14
    top = base + d
    draw(curve(base, c, m, top), colour, 3.2)
    for j in range(14):
        u = 0.1 + j * 0.065
        p = bz(base, c, m, top, u)
        off = (
            unit(-89 + (-1 if j % 2 else 1) * rng.uniform(21, 65) + 9 * sin(0.04 * f + u))
            * h
            * rng.uniform(0.14, 0.23)
            * (1 - u * 0.52)
        )
        lens(
            p,
            p + off * 0.52 + off * 1j * 0.19,
            p + off,
            abs(off) * 0.3,
            mix(colour, "99dc7a", 0.13 if near else 0),
        )
        if near:
            stroke(p, p + off, 1.2, alpha("7ab787", 0.54), abs(off) * 0.22)


def rock(z, w, h, col, rng):
    a = z - w
    b = z + w
    top = z + vec(rng.uniform(-0.42, 0.39) * w, -h)
    u = z - 0.74 * w - 0.55j * h
    v = z + 0.81 * w - 0.67j * h
    boulder = path(
        a,
        (a - 0.39j * h, u),
        (top - w * 0.42, top),
        (top + w * 0.36, v),
        (b - 0.36j * h, b),
        b + 0.48j * h,
        a + 0.33j * h,
    )
    draw(boulder, lin(top, z, col, "062c40"))
    clip(boulder)
    for j in range(7):
        p = lerp(u, v, rng.uniform(0.02, 0.99)) + vec(rng.uniform(-0.7, 0.7) * w, -0.52 * h)
        draw(
            path(p, p + w * rng.uniform(-0.6, 0.69) + 1.76j * h, p + w * 0.24 + 1.75j * h, p + w * 0.14),
            alpha("89dbb0", rng.uniform(0.035, 0.16)),
        )
    draw(boulder, alpha("64cbb0", 0.42), 7)
    for j in range(30):
        p = z + vec(w * rng.uniform(-1, 1), h * rng.uniform(-1, 0))
        stroke(
            p,
            p + vec(rng.uniform(-6, 20), rng.uniform(-12, 3)),
            rng.uniform(0.7, 2.3),
            alpha("c7edb8", rng.uniform(0.1, 0.29)),
        )
    restore()


def floor(f, cam):
    if cam.imag < 42:
        return
    # Separate depths of aquatic grasses.
    for order in range(2):
        shift = (cam.real - 1700) * (0.47 if order == 0 else 0.21)
        base = 764 + order * 116
        col = alpha("064867" if order == 0 else "053c56", 0.30 if order == 0 else 0.54)
        for i in range(4, 24):
            rng = random.Random(775 + i + order * 17)
            x = 121 * i + shift
            if abs(x - cam.real) > 890:
                continue
            z = vec(x, base - 74 * cos(i * 3.84))
            h = rng.uniform(161, 438)
            grass(z, h, col, rng, f)
            for j in range(2):
                stalk(z + rng.uniform(-45, 45), h * rng.uniform(0.45, 1.24), col, rng, f)
        rect(
            cam.real - 730,
            base - 151,
            1460,
            641,
            lin((base - 151) * 1j, (base + 64) * 1j, alpha("054567", 0), alpha("063c53", 0.66), "063550"),
        )
    for i in range(10, 32):
        x = 99 * i + 52 * sin(i * 6.46)
        if abs(x - cam.real) > 891:
            continue
        rng = random.Random(1981 + i)
        z = vec(x, 902 + 66 * sin(i * 1.48))
        rock(
            z,
            rng.uniform(58, 147),
            rng.uniform(40, 114),
            rng.choice(("276562", "285d67", "126473", "0e7175")),
            rng,
        )
        if i % 2:
            grass(z + 51j, rng.uniform(85, 181), "0b5258", rng, f, 1)
    rect(cam.real - 760, 861, 1520, 404, lin(861j, 1011j, alpha("042839", 0), "05354b", "03283d"))
    # Soft strata of river gravel.
    for i in range(12, 29):
        x = 111 * i
        if abs(x - cam.real) > 800:
            continue
        rng = random.Random(121 + i)
        for j in range(14):
            z = vec(x + rng.uniform(-61, 61), rng.uniform(881, 1078))
            r = rng.uniform(5, 41)
            bean(
                z,
                r,
                r * rng.uniform(0.19, 0.51),
                rng.uniform(-11, 12),
                rng.choice(("134555", "033041", "12515a", "084754")),
            )
            stroke(z - r * 0.71 - 9j, z + r * 0.48 - 12j, 2, alpha("88caba", 0.32), -4)
    # Stronger foreground forms remain below the action.
    for i, x in enumerate((998, 1158, 1274, 1444, 1596, 1786, 2152, 2266, 2414, 2491, 2717, 2884, 3099)):
        x = x + (x - cam.real) * 0.18
        if abs(x - cam.real) > 950:
            continue
        rng = random.Random(i + 729)
        z = vec(x, 1091 + 68 * sin(i * 3.27))
        h = rng.uniform(211, 364)
        grass(z, h, "052e3b", rng, f, 1)
        if i % 3:
            stalk(z - 72, h * 1.21, "064554", rng, f, True)
        rock(z, rng.uniform(100, 179), rng.uniform(86, 168), "154555", rng)


def lightshafts(f, cam):
    L = cam.real - 810
    p = cam.real + 291 + (1800 - cam.real) * 0.35 - 440j
    rng = random.Random(452)
    for i in range(44):
        q = vec(cam.real + rng.uniform(-1680, 1200) + 39 * sin(f * 0.034 + i), 1200)
        w = rng.uniform(58, 237)
        m = rng.uniform(0.032, 0.109) * (0.69 + 0.31 * sin(f * 0.055 + i * 3))
        col = alpha("f0ffc9", m)
        draw(path(p, q - w, q + w), lin(p + 317j, q, col, alpha("baffd7", 0.44 * m), alpha("82ffce", 0)))
    for i in range(36):
        q = vec(cam.real + rng.uniform(-2077, 1117) + 16 * cos(f * 0.054 + i * 0.7), 1268)
        draw(
            path(p, q - rng.uniform(3, 19), q + rng.uniform(4, 14)),
            lin(p + 319j, q, alpha("fcffbc", rng.uniform(0.011, 0.17)), alpha("bafabd", 0)),
        )
    # Distorted ripples on the underside of the surface.
    for i in range(214):
        x = (rng.uniform(-1000, 1000) - cam.real * 0.48 + 1000) % 2000 - 1000 + cam.real
        y = 14 + 112 * rng.random() ** 2.7
        w = rng.uniform(18, 187)
        phase = rng.uniform(0, 6.28) + 0.106 * f
        z = vec(x + 22 * sin(phase), y + 3.6 * cos(phase))
        c = rng.choice(("cfffba", "098394", "ffffd2", "ffffce", "20af9e"))
        stroke(
            z - w * 0.48,
            z + w * 0.56,
            rng.uniform(1.6, 7),
            alpha(c, rng.uniform(0.11, 0.53) * step(142, 12, y)),
            sin(phase) * 14,
        )


def depths(f, cam, clipper):
    if cam.imag < -612:
        return
    clip(clipper)
    L = cam.real - 760
    rect(
        L,
        -46,
        1520,
        1350,
        lin(-40j, 1041j, "fffdd1", "6dd8bb", "199f9e", "058590", "09647e", "114465", "07364d"),
    )
    z = vec(cam.real + 174 + 67 * sin(0.017 * f), 231)
    dot(z, 752, rad(z, 752, alpha("d4ffcc", 0.48), alpha("74e8c4", 0.18), alpha("28ddc3", 0)))
    floor(f, cam)
    lightshafts(f, cam)
    restore()


def plankton(f, cam, front):
    if cam.imag < -617:
        return
    rng = random.Random(4544 if front else 454)
    for i in range(112 if front else 474):
        z = vec(rng.uniform(488, 3335), rng.uniform(42, 1130))
        if front:
            z += 0.17 * (z.real - cam.real)
        else:
            z += (cam.real - 1800) * 0.22
        phase = i * 1.96 + f * 0.042
        z += vec(14 * sin(phase) + 0.31 * f, 7 * cos(phase) - 0.28 * f)
        r = rng.uniform(0.63, 3.48 if front else 3.09)
        if abs(z.real - cam.real) > 750 or abs(z.imag - cam.imag) > 705 or z.imag < 23:
            continue
        c = "fff5ab" if i % 4 == 0 else "d9ffe6"
        a = 0.17 + 0.47 * (1 + sin(phase)) * 0.5
        if i % 3 == 0:
            dot(z, r * 4, rad(z, r * 4, alpha(c, a * 0.33), alpha(c, 0)))
        if i % 5:
            dot(z, r, alpha(c, a))
        else:
            dot(z, r * 1.4, alpha(c, a), 1)
