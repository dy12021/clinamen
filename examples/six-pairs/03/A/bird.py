"""Alcedo atthis. Torso, head, mandibles and toe chains are animated in separate frames."""

import ink
from ink import *
from movement import body, head, grip, flight, k
from plumage import tail, wing, INK
from minnow import minnow


def feet(f):
    z, a = body(f)
    v = unit(a)
    jump = step(45.25, 57, f)
    tuck = step(53, 68, f)
    for i in (0, 1):
        startpos = z + v * ((-70 + 24 * i) + 36j)
        ankle = lerp(vec(333 + 39 * i, -479 - 4 * i), z + v * (-102 + 24 * i + 95j), jump)
        ankle = lerp(ankle, z + v * (-111 + 15 * i + 23j), tuck)
        base = lerp(vec(351 + 42 * i, -464 - 2 * i), z + v * (-130 + 20 * i + 117j), jump)
        base = lerp(base, z + v * (-127 + 18 * i + 29j), tuck)
        col = "da491d" if i else "97371c"
        draw(poly([startpos, ankle, base], False), "512933", 13)
        draw(poly([startpos, ankle, base], False), col, 10)
        line(ankle - 3j, base - 3j, "ff9945", 2.25)
        for j in range(5):
            pp = lerp(ankle, base, (j + 1) / 6)
            line(pp + 2 - 2j, pp - 2 + 2j, alpha("863e1c", 0.8), 1)
        for j in range(3):
            off = unit(-5 + lerp(0, 110 + a, tuck) + jump * 35 * (1 - tuck))
            h = base + off * ((27 - 6 * j) + 1j * (5 + j * 5)) if j < 2 else base + off * (-22 + 6j)
            arc = off * (10 + 3j) if j < 2 else off * (-9 - 1j)
            p = quad(base, lerp(base, h, 0.72) - 11j * off, h)
            draw(p, "552736", 7.8)
            draw(p, col, 5.5)
            draw(p, alpha("ffb456", 0.91), 1.55)
            stroke(
                h - 2.2j * off,
                h + off * ((1 if j < 2 else -1) + 13j),
                5.1,
                "45263a",
                -10 if j < 2 else 10,
            )


def torso(f):
    spread = flight(f)[0]
    tail(f, spread)
    # Azure mantle and upper tail coverts.
    coat = path(
        -162 + 1j,
        (-151 - 57j, -60 - 115j, 49 - 99j),
        (101 - 95j, 128 - 56j, 122 - 6j),
        (111 + 56j, 53 + 114j, -44 + 91j),
        (-101 + 78j, -121 + 44j, -162 + 1j),
    )
    draw(coat, lin(-113j, 94j, "50ede1", "0386aa", "03426a", "493330", "a43d1e"))
    draw(coat, "14314a", 1.85)
    draw(curve(-156 - 4j, -128 - 68j, -41 - 104j, 64 - 95j), "91f8df", 3.8)
    for i in range(11):
        x = -85 + i * 7
        y = -70 - 0.33 * (x + 85)
        stroke(vec(x + 20, y - 3), vec(x - 42, y + 21), 5, alpha("23cccf", 0.78), 8)
    belly = path(
        -143 + 3j,
        (-101 - 31j, -21 - 58j, 68 - 62j),
        (127 - 62j, 148 - 28j, 119 + 23j),
        (94 + 78j, 42 + 112j, -27 + 96j),
        (-65 + 89j, -114 + 53j, -143 + 3j),
    )
    draw(belly, rad(66 + 60j, 171, "ffd57a", "ffa836", "e76917", "ac361c", "672331"))
    clip(belly)
    rng = random.Random(23)
    for i in range(165):
        x = rng.uniform(-130, 124)
        y = rng.uniform(8, 104)
        turn = 0.9 * sin(0.008 * x + 0.76)
        a = vec(x, y)
        d = unit(168 - 9 * turn - min(40, x * 0.41)) * rng.uniform(10, 34)
        stroke(
            a,
            a + d,
            rng.uniform(0.9, 4),
            alpha("ffe29b" if i % 3 else "972c16", rng.uniform(0.06, 0.34)),
            rng.uniform(-2, 1),
        )
    draw(curve(119 + 18j, 93 + 78j, 44 + 106j, -20 + 93j), alpha("ffe29a", 0.78), 4)
    restore()
    draw(belly, alpha("7d301b", 0.79), 1.1)
    throat = path(
        23 - 53j,
        (66 - 79j, 99 - 79j, 130 - 49j),
        (145 - 20j, 121 + 23j, 103 + 38j),
        (97 + 43j, 91 + 48j),
        94 + 40j,
        79 + 49j,
        81 + 41j,
        66 + 48j,
        71 + 38j,
        58 + 40j,
        54 + 30j,
        (29 + 21j, 19 - 23j, 23 - 53j),
    )
    draw(throat, lin(53 - 34j, 97 + 41j, "877351", "edddab", "fff9d3"))
    for i in range(18):
        a = (57 + 3.6 * i) + 1j * (11 + 10 * sin(i * 0.37))
        stroke(a - 7 - 11j, a - 12 + 21j, 4.6, alpha("fff8d9", 0.65), -4)


def crown():
    crown = path(
        85 - 11j,
        (73 - 70j, 39 - 91j, -18 - 90j),
        (-49 - 90j, -90 - 80j, -112 - 53j),
        -102 - 55j,
        (-111 - 47j, -122 - 37j),
        -112 - 40j,
        -128 - 24j,
        -115 - 26j,
        -129 - 11j,
        -115 - 15j,
        -125 - 1j,
        -114 - 3j,
        (-117 + 11j, -112 + 26j, -99 + 39j),
        (-90 + 52j, -67 + 67j, -42 + 74j),
        (-10 + 84j, 26 + 73j, 59 + 42j),
        (72 + 33j, 80 + 15j, 85 - 11j),
    )
    draw(crown, rad(8 - 96j, 158, "18c3c3", "056b84", "06395a", "051e3c"))
    draw(crown, "062740", 1.75)
    clip(crown)
    # The little bars on each feather follow the dome of the skull.
    rng = random.Random(30)
    for r in range(6):
        for i in range(13):
            x = -127 + i * 17 + (r % 2) * 8 + rng.uniform(-3, 3)
            y = -83 + r * 11.5 + 0.0036 * (x + 14) ** 2 - 0.07 * x + rng.uniform(-2.2, 2.2)
            ang = 175 - 0.35 * (x + 22) - r * 3.2
            length = rng.uniform(14, 28)
            at = vec(x, y)
            u = unit(ang)
            stroke(at - u * 2, at + u * length, 10, alpha("032644", 0.61), -2)
            stroke(
                at, at + u * length * 0.87, rng.uniform(4, 7.3), mix("20c5c6", "0997be", rng.random()), -2
            )
            stroke(
                at + u * 3 + u * 1.45j,
                at + u * length * 0.65 + u * 1.8j,
                1.82,
                alpha("a9ffed", rng.uniform(0.51, 0.88)),
                -1.4,
            )
    for i in range(100):
        x = rng.uniform(-123, 67)
        y = rng.uniform(-95, -35)
        a = vec(x, y)
        d = unit(176 - 0.28 * (x + 15)) * rng.uniform(11, 22)
        stroke(a, a + d, rng.uniform(0.6, 1.5), alpha("6ef2e2", rng.uniform(0.13, 0.51)), -1.55)
    draw(curve(81 - 18j, 60 - 101j, -45 - 112j, -114 - 49j), alpha("95fae8", 0.85), 5)
    restore()
    draw(curve(84 - 13j, 67 - 97j, -44 - 116j, -111 - 53j), "52dfd8", 1.45)
    for i in range(8):
        p = -80 - 50j + i * 5j
        stroke(p, p - 40 + 21j, 3.3, alpha("048cad", 0.8), 2.5)
    # Pale post-auricular patch.
    white = path(
        -67 - 1j,
        (-89 + 1j, -99 + 7j, -114 + 14j),
        -105 + 15j,
        -117 + 23j,
        -110 + 23j,
        -115 + 32j,
        -107 + 29j,
        (-99 + 41j, -78 + 46j, -55 + 36j),
        (-43 + 16j, -67 - 1j),
    )
    draw(white, lin(-98 + 39j, -73 + 7j, "f4d5a0", "ffffeb", "d7d69f"))
    for j in range(9):
        a = vec(-72, 3 + j * 3)
        stroke(a, a - 34 + 14j, 2.5, alpha("fffcef", 0.66), -2)
    # White throat and blue moustache.
    bib = path(
        -27 + 48j,
        (1 + 40j, 30 + 7j, 75 + 9j),
        (80 + 36j, 69 + 66j, 25 + 78j),
        (-14 + 86j, -27 + 64j, -27 + 48j),
    )
    draw(bib, lin(-16 + 41j, 56 + 56j, "e6cea2", "fff5d2", "fffeeb"))
    for i in range(15):
        x = -18 + 4 * i
        y = 69 + 0.7 * i - 0.023 * i * i
        stroke(vec(x + 8, y - 22), vec(x - 5, y + 7), 6.2, alpha("fffbdf", 0.75), -3)
    mask = path(
        -108 - 8j,
        (-62 - 42j, -10 - 42j, 26 - 32j),
        (57 - 29j, 83 - 18j, 90 - 8j),
        (72 + 15j, 40 + 22j, 21 + 38j),
        (0 + 57j, -29 + 74j, -60 + 69j),
        -54 + 67j,
        -76 + 65j,
        -69 + 62j,
        -94 + 54j,
        -87 + 51j,
        -96 + 46j,
        (-66 + 39j, -53 + 28j, -49 + 14j),
        (-65 - 1j, -95 - 7j, -108 - 8j),
    )
    draw(mask, lin(-23 - 22j, -48 + 72j, "031a33", "07223d", "025c83", "0095a6"))
    for i in range(12):
        t = i / 12
        a = qz(-5 + 33j, -34 + 55j, -85 + 53j, t)
        stroke(a + 21 - 2j, a - 9 + 7j, 3.45, alpha("1cc2c6", 0.58), -4)
    patch = path(
        7 - 8j,
        (-13 - 22j, -34 - 20j, -59 - 13j),
        -54 - 11j,
        -80 - 4j,
        -72 - 2j,
        -88 + 6j,
        -81 + 6j,
        -91 + 12j,
        -84 + 12j,
        -90 + 19j,
        -83 + 20j,
        -82 + 25j,
        (-72 + 43j, -31 + 46j, -8 + 30j),
        (4 + 22j, 12 + 3j, 7 - 8j),
    )
    draw(patch, rad(-16 + 6j, 75, "ffd361", "ff9928", "e7620d", "ad3515"))
    clip(patch)
    rng = random.Random(532)
    for i in range(71):
        x = rng.uniform(-79, 9)
        y = rng.uniform(-20, 41)
        a = vec(x, y)
        stroke(
            a,
            a - vec(rng.uniform(12, 30), rng.uniform(-14, 2)),
            rng.uniform(0.65, 2.3),
            alpha("ffe996" if i % 3 else "ac2113", rng.uniform(0.13, 0.52)),
            -3,
        )
    restore()
    # Lores.
    draw(
        path(37 - 16j, (47 - 34j, 60 - 35j, 79 - 21j), 88 - 8j, (64 - 14j, 42 - 6j, 37 - 16j)),
        lin(44 - 24j, 80 - 11j, "d75016", "ffb224", "ffda76"),
    )
    stroke(43 - 18j, 74 - 24j, 4.5, "ffd66b", -8)
    stroke(2 - 23j, 41 - 27j, 2.2, "2a909d", -11)


def eye(f):
    blink = gauss(f, 12.6, 1.18) + gauss(f, 92, 1.5) + gauss(f, 198, 1.35)
    save(20 - 6j, -8, 1, 1 - 0.96 * blink)
    dot(0, 23, "04192b")
    dot(0, 19.8, lin(-19j, 20j, "013046", "194c59", "ffb360"))
    dot(0, 17.7, rad(8 + 16j, 29, "bf6024", "743315", "351f24", "071b2b"))
    pp = vec(0.44 * step(12, 24, f), 2.1 * gauss(f, 34, 16))
    dot(pp, 14.4, rad(3 + 9j, 25, "050f18", "05101f", "072034", "3e6770"))
    draw(quad(-12 + 6j, -4 + 19j, 10 + 11j), alpha("faad42", 0.74), 1.22)
    bean(-4 - 10j, 10, 4.5, -24, alpha("5aadd4", 0.44))
    dot(3 - 9j, 4.6, "ffffee")
    dot(-6 - 7j, 1.85, "efffff")
    dot(9 + 6j, 1.15, "b2ebe7")
    restore()


def mandible(f, lower):
    gap = 16 * gauss(f, 150.6, 6.3) + 4.9 * step(154, 158, f)
    if lower:
        save(45 + 3j, gap * 0.77)
        p = path(
            -6 + 0j,
            (41 - 6j, 123 - 5j, 204 + 0j),
            (175 + 9j, 97 + 17j, 51 + 21j),
            (23 + 23j, 5 + 16j, -6 + 0j),
        )
        draw(p, lin(36 - 2j, 45 + 24j, "272135", "6e3222", "db6023", "ffbc4d"))
        draw(p, "142433", 2.1)
        draw(
            path(5 + 8j, (57 + 10j, 135 + 8j, 201), (106 + 17j, 47 + 22j), (23 + 23j, 5 + 8j)),
            lin(32 + 6j, 172 + 3j, "fe9e2b", "c75722", "4b2929"),
        )
        stroke(37 + 19j, 130 + 12j, 1.5, "ffcc68", 0.5)
        restore()
    else:
        save(45 + 3j, -gap * 0.23)
        p = path(
            -5 - 2j,
            (9 - 18j, 23 - 23j, 40 - 21j),
            (85 - 18j, 182 - 7j, 206 - 1j),
            (211 + 2j, 205 + 2j),
            (145 + 3j, 60 + 6j, 14 + 4j),
            (-3 + 3j, -5 - 2j),
        )
        draw(p, lin(94 - 18j, 91 + 5j, "536572", "243d51", "0e2138", "09192b"))
        draw(p, "061c2c", 1.65)
        stroke(20 - 14j, 200, 3.3, "99abb0", -0.5)
        stroke(11 - 10j, 142 - 4j, 3.5, "5b7382", -6)
        stroke(27 - 18j, 194 - 4j, 1.4, "efdec6", -1.8)
        bean(36 - 10j, 12, 2.6, -4, "101924")
        stroke(25 - 7j, 51 - 11j, 1, "7093a1", 2)
        restore()


def bird(f):
    z, a = body(f)
    h, b = head(f)
    save(z, a)
    wing(f, True)
    restore()
    feet(f)
    save(z, a)
    torso(f)
    restore()
    save(h, b)
    crown()
    mandible(f, True)
    restore()
    minnow(f)
    save(h, b)
    mandible(f, False)
    eye(f)
    restore()
    save(z, a)
    wing(f)
    restore()
