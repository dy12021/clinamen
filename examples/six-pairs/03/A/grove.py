"""Carved bark, autumn maples and silvergrass on the riverbank."""

import ink
from ink import *
from movement import surface


def maple(z, angle, r, colour, lean=1, detail=True):
    save(z, angle, r / 50, r * lean / 50)
    dark = mix(colour, "72182a", 0.36)
    pale = mix(colour, "ffda66", 0.5)
    # Seven palmate lobes with cut teeth.
    tips = [(-112, 24), (-77, 37), (-37, 45), (0, 53), (34, 47), (71, 39), (104, 23)]
    pts = [0]
    veins = []
    for i, (a, l) in enumerate(tips):
        v = unit(a - 90)
        base = lerp(v, unit((tips[i - 1][0] if i else -163) - 90), 0.5) * (0.295 * l)
        end = lerp(v, unit((tips[i + 1][0] if i < 6 else 154) - 90), 0.5) * (0.28 * l)
        tip = v * l
        t = norm(tip) * 1j
        w = 0.147 * l
        pts.extend(
            [
                base,
                tip * 0.45 - t * w,
                tip * 0.43 - t * w * 0.68,
                tip * 0.64 - t * w * 0.91,
                tip * 0.61 - t * w * 0.56,
                tip * 0.83 - t * w * 0.52,
                tip * 0.78 - t * w * 0.31,
                tip,
                tip * 0.73 + t * w * 0.45,
                tip * 0.78 + t * w * 0.26,
                tip * 0.56 + t * w * 0.81,
                tip * 0.59 + t * w * 0.61,
                tip * 0.4 + t * w,
                end,
            ]
        )
        veins.append(tip)
    p = poly(pts)
    draw(p, lin(-17 + 10j, 25 - 31j, dark, colour, pale))
    if detail:
        draw(p, alpha(dark, 0.67), 1.01)
        for i, t in enumerate(veins):
            draw(path(0, t * 0.47 + norm(t) * 5j, t), alpha("ffe780", 0.20))
            stroke(0, t * 0.91, 0.93, alpha("ffe79c", 0.58), 1.32)
    draw(quad(-3 + 15j, 2 + 6j, 0), dark, 1.44)
    restore()


def sprig(a, b, c, d, w, c0="3c2936", c1="995435", shine="ec9c4a", age=0):
    p = curve(a, b, c, d)

    def q(t):
        return bz(a, b, c, d, t)

    def n(t):
        return norm(q(t + 0.001) - q(t - 0.001)) * 1j

    def r(t):
        return w * (0.55 - 0.46 * t + 0.037 * sin(t * 21 + age))

    points = [j / 26 for j in range(27)]
    shape = poly([q(t) + n(t) * r(t) for t in points] + [q(t) - n(t) * r(t) for t in points[::-1]])
    draw(shape, lin(a, d, c0, mix(c0, c1, 0.39), c1))
    draw(shape, alpha(c0, 0.91), 0.8 if w < 14 else 1.46)
    for i in (0, 1):
        h = 0.79 - 0.24 * i
        path_ = spline([q(t) - n(t) * r(t) * h for t in points])
        draw(path_, alpha(shine, 0.58 if i == 0 else 0.24), w * (0.04 + 0.04 * i))
    if w > 17:
        rng = random.Random(round(w * 17))
        clip(shape)
        for i in range(int(w * 2.06)):
            t = rng.random()
            z = q(t)
            o = rng.uniform(-1, 1)
            t1 = t + rng.uniform(0.01, 0.13)
            z1 = q(t1) - n(t1) * r(t1) * (o + rng.uniform(-0.24, 0.24))
            col = rng.choice((c0, "3e2026", "482534", shine, "d68c4b"))
            stroke(
                z - n(t) * r(t) * o,
                z1,
                rng.uniform(1, w * 0.065),
                alpha(col, rng.uniform(0.19, 0.74)),
                rng.uniform(-4, 5),
            )
        restore()


def twig(z, d, f, rng, n=7, base=30, wind=0, sat=0):
    rot = degree(d)
    c = z + d * 0.49 + norm(d) * 1j * 13
    draw(quad(z, c, z + d), "7a402c", 2.33)
    draw(quad(z - 1j, c - 1j, z + d - 1j), "db8c45", 0.86)
    for i in range(n):
        u = 0.25 + i * 0.74 / max(1, n - 1)
        off = qz(z, c, z + d, u)
        a = rot + (-1 if i % 2 else 1) * rng.uniform(17, 53) + sin(0.089 * f + u * 6 + wind) * 4
        stem = unit(a) * rng.uniform(13, 34)
        draw(quad(off, off + stem * 0.58 - 2j, off + stem), "82442c", 1.2)
        col = rng.choice(("aa2920", "cb3020", "df3c19", "e45316", "f16d1a", "f09619", "ffb32e"))
        r = base * rng.uniform(0.66, 1.32)
        maple(
            off + stem,
            a + 90 + rng.uniform(-29, 24) + 6 * sin(0.069 * f + wind + u * 3),
            r,
            mix(col, "ffcf67", sat),
            rng.uniform(0.54, 1.07),
            base > 17,
        )


def perch(f, cam):
    if cam.real > 1370:
        return
    sway = 0 if f < 48 else sin((f - 48) * 0.42) * exp(-(f - 48) * 0.075) * 6
    save(sway * 1j)
    rng = random.Random(515)
    # Downstream fork.
    sprig(97 - 386j, 229 - 391j, 293 - 368j, 487 - 313j, 22)
    sprig(371 - 345j, 418 - 350j, 480 - 384j, 557 - 367j, 8)
    for a, d, r in [
        (439 - 366j, 114 + 4j, 26),
        (477 - 316j, 88 + 62j, 30),
        (328 - 357j, 42 + 85j, 21),
        (235 - 374j, -19 + 62j, 21),
    ]:
        twig(a, d, f, rng, 5, r, a.imag)
    # Water-worn main branch, a little spring at takeoff.
    sprig(-291 - 108j, -17 - 176j, 50 - 378j, 313 - 427j, 132)
    sprig(82 - 320j, 214 - 402j, 348 - 492j, 546 - 425j, 78)
    sprig(299 - 432j, 351 - 452j, 407 - 457j, 461 - 438j, 45)
    sprig(436 - 444j, 499 - 454j, 511 - 504j, 610 - 500j, 14)
    sprig(548 - 490j, 575 - 507j, 559 - 524j, 584 - 541j, 5)
    # Broken spurs and curled bark.
    draw(
        path(235 - 402j, 216 - 437j, 213 - 460j, 221 - 457j, 229 - 438j, 245 - 423j, 270 - 415j),
        lin(214 - 439j, 249 - 416j, "ae7042", "643440", "372639"),
    )
    bean(218 - 457j, 5, 2, 15, "ffd18d")
    for j in range(5):
        bean(
            283 - 415j, 17 - j * 2.7, 8 - j * 1.22, -24, alpha("dda263" if j % 2 else "48232a", 0.72), 1.6
        )
    # Sunlit edge under the toes.
    draw(curve(293 - 440j, 347 - 463j, 393 - 470j, 450 - 454j), "543023", 9)
    draw(curve(293 - 443j, 347 - 465j, 393 - 472j, 450 - 457j), "d18c42", 4)
    draw(curve(294 - 445j, 347 - 467j, 393 - 474j, 445 - 459j), "ffcb72", 1.25)
    for i in range(80):
        t = rng.uniform(0, 1)
        z = bz(145 - 377j, 222 - 435j, 309 - 469j, 435 - 464j, t)
        z += vec(rng.uniform(-6, 8), rng.uniform(-1, 8) + 4 * cos(t * 8))
        if 328 < z.real < 423:
            continue
        w = rng.uniform(2, 8)
        bean(z, w, w * 0.62, -24, rng.choice(("718740", "496447", "a7b748", "bcad42", "8d9a39")))
        if i % 3 == 0:
            stroke(z - w, z + w - 5j, 1.6, "ffda66", -2)
    twig(521 - 481j, 93 - 14j, f, rng, 5, 21, 11)
    twig(487 - 443j, 108 + 32j, f, rng, 5, 19, 1, 0.22)
    restore()


def canopy(f, cam):
    # Peripheral foliage casts the frame into relief.
    if cam.real < 1370:
        save((500 - cam.real) * 0.18 + vec(0, 5 * sin(0.073 * f)))
        rng = random.Random(883)
        sprig(-119 - 884j, 15 - 900j, 202 - 939j, 422 - 899j, 43)
        sprig(206 - 922j, 285 - 868j, 284 - 851j, 358 - 840j, 17)
        sprig(97 - 911j, 179 - 879j, 162 - 766j, 210 - 730j, 22)
        for i, (z, d, n, r) in enumerate(
            [
                (303 - 917j, 164 + 28j, 8, 41),
                (282 - 861j, 58 + 18j, 5, 34),
                (218 - 923j, 98 - 93j, 6, 41),
                (176 - 783j, 37 + 84j, 6, 36),
                (131 - 878j, -31 + 153j, 9, 40),
                (129 - 911j, 121 + 66j, 6, 45),
                (404 - 900j, 103 - 32j, 5, 35),
                (160 - 890j, -58 + 20j, 5, 54),
            ]
        ):
            twig(z, d, f, rng, n, r, 1.6 * i)
        restore()
    if cam.real > 2970:
        save(4220 + (3920 - cam.real) * 0.2 - 1090j + 4j * sin(0.068 * f))
        rng = random.Random(441)
        sprig(439 - 135j, 240 - 94j, 153 + 14j, -88 - 24j, 36)
        sprig(202 - 31j, 123 + 15j, 150 + 68j, 40 + 77j, 19)
        for i, (z, d, n, r) in enumerate(
            [
                (39 - 17j, -119 + 15j, 7, 32),
                (16 - 14j, -84 - 36j, 5, 31),
                (145 - 4j, -48 + 93j, 6, 39),
                (98 + 47j, -103 + 46j, 7, 32),
                (130 + 44j, 118 + 31j, 9, 42),
            ]
        ):
            twig(z, d, f, rng, n, r, 1.1 * i, 0.05)
        restore()


def reeds(f, cam, front):
    if cam.imag > 467:
        return
    clip(poly([cam.real - 770 - 1300j, cam.real + 770 - 1300j, cam.real + 770 - 2j, cam.real - 770 - 2j]))
    rng = random.Random(883 if front else 972)
    # Low arcs of silver-grass and ripening seed heads.
    for x, width, count in [
        (90, 248, 12),
        (910, 91, 4),
        (1655, 318, 15),
        (2020, 88, 5),
        (2889, 142, 12),
        (3360, 231, 12),
        (4040, 164, 9),
        (4450, 269, 9),
    ]:
        bias = (x - cam.real) * (0.21 if front else -0.085)
        if abs(x + bias - cam.real) > 1200:
            continue
        rng.seed(x + (13 if front else 0))
        direction = rng.choice((1, -1))
        for i in range(count):
            px = x + rng.uniform(-width, width)
            y = 88 if front else -87
            p = vec(px + bias, y + 17 * cos(i))
            h = rng.uniform(172, 418) if front else rng.uniform(74, 219)
            if x in (90, 4450):
                h *= 1.12
            if x in (3360, 4040):
                h *= 0.73
            lean = sin(f * 0.048 + px * 0.009 + 1.1) * 0.073
            q = vec(h * (direction * rng.uniform(0.02, 0.37) + lean), -h)
            c = (
                rng.choice(("133f44", "255452", "406640", "6c7a46"))
                if front
                else rng.choice(("5e7349", "668655", "8b8d56", "576f50"))
            )
            c1 = mix(c, "edca68", 0.21)
            stem = quad(p, p - 1j * h * 0.65, p + q)
            draw(stem, c, 2.4 if front else 1.55)
            for j in range(4):
                d = 1 if j % 2 else -1
                a = p + q * (0.18 + 0.14 * j) - 0.08j * h
                b = a + vec(h * d * (rng.uniform(0.25, 0.58) + lean), h * rng.uniform(-0.32, 0.06))
                u = a + (b - a) * 0.52 - 1j * h * 0.26
                w = rng.uniform(6, 14)
                v = norm(b - a) * 1j * w
                draw(path(a, (u + v, b), (u - v, a)), lin(a, b, c, c1))
                draw(quad(a, u - v * 0.66, b), alpha("f2cf78", 0.50), 1.43)
            if i % 3 and h < 396:
                stroke(
                    p + q, p + q + unit(degree(q) + direction * 24) * (h * 0.15), 2.6, c, direction * 3
                )
                continue
            t = p + q
            ang = degree(q) + direction * 19
            off = unit(ang) * (h * 0.13)
            draw(quad(t, t + off * 0.32 - 4j, t + off), c1, 1.5)
            for j in range(19):
                a = t + off * j / 19
                b = a + unit(ang + rng.uniform(-26, 26)) * rng.uniform(12, 28)
                stroke(a, b, rng.uniform(2.6, 5), rng.choice(("ffe4aa", "f8bc66", "d4904a", "f3c06d")), 2)
    restore()


def falling(f, cam, fore=False):
    rng = random.Random(991)
    for i in range(33):
        x = rng.uniform(-300, 4480)
        y = rng.uniform(-1450, -220)
        r = rng.uniform(9, 29)
        phase = rng.uniform(0, 9)
        big = i % 4 == 0
        if big != fore:
            continue
        if i == 20:
            continue
        pos = vec(
            x + f * (1.13 + phase * 0.09) + 44 * sin(f * 0.073 + phase),
            y + 2.34 * f + 21 * sin(0.095 * f + phase),
        )
        if i == 2:
            pos = vec(624 + f * 2 + 54 * cos(f * 0.091), -862 + 4.3 * f + 32 * cos(f * 0.138))
            r = 25
        a = phase * 49 + f * 2.2
        lean = 0.6 + 0.41 * sin(0.12 * f + phase)
        c = ("c13c17", "f88b18", "db5a1a", "ffc34f")[i % 4]
        if abs(pos.real - cam.real) > 820 or abs(pos.imag - cam.imag) > 760 or pos.imag > -20:
            continue
        if fore:
            pos += 0.13 * (pos.real - cam.real)
        maple(pos, a, r * 1.26 if big else r, c, lean, r > 17)
