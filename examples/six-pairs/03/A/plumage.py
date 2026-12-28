from ink import *
from movement import flight

INK = "10263e"


def feather(a, b, w, arc, c0, c1, c2, edge, spot=0, detail=0):
    d = b - a
    n = norm(d) * 1j
    if abs(d) < 1:
        return
    pre = a + 0.44 * d + 0.56 * n * arc
    end = b - 0.16 * d + 0.25 * n * arc
    bl = a + 0.28 * d + n * (arc * 0.44 + w * 0.74)
    br = a + 0.28 * d + n * (arc * 0.44 - w * 0.74)
    left = b - 0.09 * d + n * (arc * 0.18 + w * 0.50)
    right = b - 0.09 * d + n * (arc * 0.18 - w * 0.61)
    p = path(
        a,
        (bl, pre + n * w, left),
        (b + n * w * 0.28, b - n * w * 0.32, right),
        (pre - n * w * 0.9, br, a),
    )
    draw(p, lin(a, b, c0, c1, c2))
    draw(p, edge, 0.85)
    draw(curve(a + d * 0.13 + n * (arc * 0.2), pre, end, b - 0.035 * d), alpha("86cddb", 0.54), 0.67)
    draw(
        path(a, (bl, pre + n * w, left), (b + n * w * 0.28, b - 0.02 * d, b - 0.014 * d), (end, pre, a)),
        alpha("001831", 0.18),
    )
    if detail:
        for m in range(4):
            t = 0.44 + m * 0.113
            pt = a + d * t + n * arc * t * (1 - t) * 1.8
            stroke(pt, pt + d * 0.084 - n * w * (0.65 - m * 0.035), 0.7, alpha("9ee8ed", 0.28), 0.6)
        draw(
            curve(pre - n * w * 0.75, end - n * w * 0.78, right - n * w * 0.09, b - 0.01 * d),
            alpha("84ecfa", 0.44),
            0.81,
        )
    if spot:
        cen = a + d * 0.75 + n * arc * 0.38
        a1 = degree(d)
        bean(cen, w * 0.34, w * 0.21, a1, spot)
        bean(cen - d * 0.04 - n * w * 0.095, w * 0.155, w * 0.08, a1, alpha("edfff9", 0.9))


def tail(f, spread):
    lift = gauss(f, 13, 3) * 7 - 4 * gauss(f, 32, 5) + sin(f * 0.3) * 2 - 11 * gauss(f, 49, 5)
    save(-120 - 4j, lift)
    for i in range(7):
        u = i / 6
        end = -125 + 10 * abs(u - 0.5) + 1j * ((u - 0.5) * (61 + spread * 24) - 8)
        a = -3 + 1j * (u - 0.5) * 32
        feather(
            a,
            end,
            18,
            6 * (u - 0.5),
            "063555",
            "0b7290" if i % 2 else "025475",
            mix("13354f", "042c42", u),
            "0c2941",
            0,
            1,
        )
    stroke(-2 - 20j, -111 - 26j, 12, "0a97bb", 8)
    stroke(-5 - 24j, -101 - 28j, 2.6, "5cd8dc", 4)
    restore()


def wing(f, far=False):
    exposure, l1, l2, sweep = flight(f - (1 if far else 0))
    if far and exposure < 0.04:
        return
    if far:
        l2 += 0.066

    # The leading wrist folds independently, leaving the long outer primaries slightly behind each beat.
    def pose(p, level, tip=False):
        x, y = p.real, -p.imag
        u = max(0, y - 42)
        if far:
            x += u * (0.79 + 0.13 * max(level, 0))
            y *= 0.86
        else:
            x -= u * (0.04 + 0.18 * sweep)
        x -= u * (1 - level * level) * (0.12 if far else 0.35)
        yy = -42 - (y - 42) * level + (1 - level * level) * (x * 0.11 + 34)
        if tip:
            x += u * (1 - abs(level)) * 0.07 * max(0, l1 - l2)
        return x + yy * 1j

    def deform(folded, open_, l, tip=False):
        return lerp(folded, pose(open_, l, tip), exposure)

    def row(folded, unfolded, l, tip=False):
        return lambda t: deform(chain(folded, t), chain(unfolded, t), l, tip)

    tip = row(
        [-212 - 6j, -200 + 3j, -176 + 17j, -148 + 27j, -117 + 31j, -87 + 37j, -47 + 38j, -15 + 25j],
        [
            -41 - 363j,
            -84 - 392j,
            -139 - 389j,
            -198 - 370j,
            -249 - 328j,
            -279 - 277j,
            -282 - 226j,
            -274 - 183j,
            -250 - 141j,
            -225 - 106j,
            -197 - 82j,
            -169 - 65j,
            -135 - 53j,
        ],
        l2,
        True,
    )
    root = row(
        [-87 - 46j, -79 - 39j, -67 - 34j, -47 - 22j, -24 - 13j, 2 + 0j],
        [12 - 190j, -12 - 182j, -40 - 158j, -61 - 123j, -67 - 92j, -41 - 62j],
        l1,
    )
    socket = row(
        [-11 - 69j, -33 - 60j, -38 - 40j, -15 - 18j, 6 - 2j],
        [26 - 121j, 7 - 116j, -16 - 104j, -27 - 82j, -23 - 60j],
        l1,
    )
    lesser = row(
        [-117 - 47j, -110 - 18j, -90 + 9j, -45 + 19j, -14 + 10j, 12 + 3j],
        [8 - 227j, -54 - 220j, -113 - 191j, -136 - 147j, -122 - 97j, -86 - 65j],
        0.73 * l1 + 0.27 * l2,
    )
    shoulder = 15 - 39j if not far else 8 - 52j
    if far:
        save(4 - 12j)

    def clr(c):
        return mix(c, "062342", 0.32) if far else c

    p = poly(
        [shoulder, root(0)]
        + [lerp(tip(i / 20), root(i / 20), 0.37) for i in range(21)]
        + [root(1), -12 - 10j]
    )
    draw(p, clr("0c475e"))
    for i in range(16, -1, -1):
        u = i / 16
        t = tip(u)
        a = root(u)
        a = lerp(a, socket(u), 0.26)
        w = lerp(16 + 2 * cos(u * 3), (36 if far else 29) - 4 * u, exposure)
        cc = sin(i * 13.1) * 0.12 + 0.56
        way = lerp(-9, (-30 + 13 * u) * l2, exposure)
        feather(
            a,
            t,
            w,
            way,
            clr("0a8299"),
            clr(mix("0c6886", "13405f", cc)),
            clr(mix("08253f", "1f4f70", cc)),
            clr("082a45"),
            0,
            1,
        )
    for i in range(14, -1, -1):
        u = i / 14
        t = lerp(root(u), tip(u), 0.58 + 0.025 * cos(i * 1.73))
        a = socket(u)
        feather(
            a,
            t,
            lerp(18, 24, exposure),
            -11 * lerp(1, l1, exposure),
            clr("0486a2"),
            clr("137e9a" if i % 2 else "116285"),
            clr("0b4868"),
            clr("093652"),
            clr("53d4dc") if i > 1 else 0,
            1,
        )
    for i in range(12, -1, -1):
        u = i / 12
        a = lerp(socket(u), shoulder, 0.42)
        feather(
            a,
            lesser(u),
            lerp(18, 22, exposure),
            -7 * lerp(1, l1, exposure),
            clr("106884"),
            clr("018aaa"),
            clr("075271" if i % 3 else "096386"),
            clr("064666"),
            clr("70f2e3"),
        )
    # The alula is drawn in the local forearm plane: no crease flips at mid-stroke.
    O = lerp(6 - 34j, -1 - 39j, exposure)
    A = deform(-106 - 52j, 7 - 183j, l1)
    if not far:
        A -= 29 * exposure * (1 - l1 * l1)
    v = norm(A - O)
    n = 1j * v
    W = 42 + 4 * abs(l1)
    S = O - v * 36
    B = O - v * 37 + n * W * 0.84
    G = lerp(O, A, 0.53) + n * W * 1.53
    E = O - v * 27 - n * W * 1.67
    D = lerp(O, A, 0.76) - n * W * 1.50
    cap = path(S, (B, G, A), (D, E, S))
    draw(cap, lin(O + n * W, O - n * W, clr("21d2ca"), clr("047f9e"), clr("045677")))
    clip(cap)
    for j in range(5):
        for i in range(8):
            u = (i - 0.37 * (j % 2) + 0.14 * sin(4 * i - j)) / 7
            offset = (j - 2) * 16
            t = lerp(O - v * 29, A, u * 0.94 + 0.15) + n * (offset + 3 * sin(u * 7))
            a = t - v * 47 + n * (offset * -0.17 + 17)
            col = clr(mix("0181a5", "21cfc5", (j / 5) ** 1.4))
            feather(a, t, 13, -3, col, col, clr(mix("044d6e", "0096a0", j / 5)), alpha("044967", 0.23), 0)
    for j in range(3):
        for i in range(7):
            t = 0.014 + 0.139 * i + 0.036 * sin(i * 4 + j * 1.7)
            off = (-25 + 17 * j) * (1 - 0.83 * abs(t - 0.31) ** 1.5)
            at = lerp(O, A, t) + n * off
            if i == 6 and j == 0:
                continue
            size = 0.9 + 0.21 * sin(i * 1.68 + j * 2.5)
            bean(at, 5.1 * size, 2.65 * size, degree(v) - 21, clr("68e8e4"))
            bean(at - v * 1.9 + n * 0.62, 2.43 * size, 1.39 * size, degree(v) - 21, clr("affff0"))
    for j in range(20):
        t = 0.04 + j * 0.046
        z = bz(S, B, G, A, t)
        d = bz(S, B, G, A, t + 0.13) - z
        vec1 = norm(O - z)
        stroke(
            z + vec1 * (3 + 2 * sin(j * 2)),
            z + 0.81 * d + vec1 * (14 + 7 * cos(j * 0.8)),
            1.65,
            alpha("a4f6dd", 0.46),
            2,
        )
    restore()
    draw(curve(S, B, G, A), clr("7ce4db"), 1.38)
    if far:
        restore()
