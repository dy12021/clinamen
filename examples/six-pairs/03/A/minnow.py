from ink import *
from movement import prey


def minnow(f):
    z, a, b = prey(f)
    if f < 98:
        return
    save(z, a)

    def pt(x, y=0):
        t = max(0, -x / 90)
        return vec(x, y + b * t * t)

    def fin(base, back, tip, fore, c0="d64b25", c1="ffb646", n=7):
        p = path(base, (back, tip), (fore, base))
        draw(p, lin(base, tip, alpha(c0, 0.91), alpha(c1, 0.86)))
        draw(p, alpha("7b361f", 0.76), 0.84)
        for i in range(1, n):
            u = i / n
            a = qz(base, fore, tip, u)
            t = qz(base, back, tip, u)
            draw(quad(lerp(base, t, 0.32), lerp(a, t, 0.45), t), alpha("fff4b2", 0.7), 0.84)

    # Semi-transparent caudal fin and branching rays.
    a0 = pt(-65, -7)
    a1 = pt(-64, 8)
    t0 = pt(-122, -35)
    t1 = pt(-120, 39)
    b0 = pt(-103, -3)
    b1 = pt(-104, 11)
    p = path(
        a0,
        (pt(-88, -13), pt(-100, -33), t0),
        (pt(-118, -21), b0),
        (pt(-109, 20), t1),
        (pt(-102, 37), pt(-93, 20), a1),
    )
    draw(p, lin(a0, t0, "983622", "f36024", "ffc054"))
    draw(p, alpha("883c24", 0.92), 0.95)
    for i in range(13):
        s = i / 12
        a = lerp(a0, a1, s)
        t = lerp(t0, b0, 2 * s) if s <= 0.5 else lerp(b0, t1, 2 * s - 1)
        stroke(a, t, 1.05, alpha("fff8ae", 0.68), 2 - 4 * s)
    fin(pt(-22, -19), pt(-51, -23), pt(-46, -44), pt(-12, -44))
    fin(pt(11, 17), pt(-31, 35), pt(-25, 44), pt(2, 41))
    fin(pt(-39, 12), pt(-56, 15), pt(-60, 26), pt(-37, 20))
    whole = path(
        pt(-73, -7),
        (pt(-41, -10), pt(-10, -31), pt(24, -27)),
        (pt(42, -26), pt(56, -18), pt(70, -6)),
        (pt(76, -2), pt(68, 0)),
        (pt(74, 5), pt(66, 8)),
        (pt(33, 31), pt(9, 30), pt(-18, 22)),
        (pt(-42, 16), pt(-54, 8), pt(-73, 8)),
        (pt(-69, 2), pt(-73, -7)),
    )
    draw(whole, lin(-29j, 30j, "06364a", "019c95", "a5e4b7", "fff7d2", "ffd480", "e16429"))
    clip(whole)
    draw(whole, lin(pt(-72), pt(25), alpha("d97522", 0.54), alpha("ffc683", 0), alpha("fff4ce", 0.16)))
    stroke(pt(-61, 2), pt(48, -1), 4, alpha("1c6857", 0.73), -4)
    for j in range(-3, 4):
        for i in range(11):
            x = -65 + i * 9.1 + 4 * (j % 2)
            y = j * 6.2
            g = pt(x, y)
            draw(quad(g - 3.2j, g - 7 + 1j, g + 3.2j), alpha("37635e", 0.47), 0.65)
            stroke(g - 3j, g - 3.6, 2.1, alpha("fffadd", 0.71 if j < 1 else 0.40), 0.55)
    for i in range(7):
        stroke(pt(-44 + i * 12, -22), pt(-54 + i * 12, -10), 6, alpha("072942", 0.36))
    stroke(pt(-56, -8), pt(39, -14), 4.6, alpha("dffffd", 0.88), -9)
    draw(quad(pt(-50, 13), pt(-1, 33), pt(60, 10)), alpha("fffbea", 0.9), 2.8)
    cheek = path(32 - 28j, (20 - 24j, 17 + 8j, 37 + 27j), 88 + 21j, 85 - 30j)
    draw(cheek, lin(47 - 28j, 49 + 22j, "086564", "92e0bb", "fffaae", "ff993d"))
    draw(curve(31 - 19j, 21 - 11j, 15 + 8j, 39 + 18j), "714626", 1.35)
    draw(quad(34 - 17j, 18 + 5j, 38 + 14j), "fff6bc", 2.2)
    draw(quad(57 + 1j, 61 + 3j, 71 + 0j), "7f3827", 1.5)
    restore()
    draw(whole, "123948", 1.45)
    draw(quad(pt(-24, 22), pt(23, 35), pt(67, 8)), "fff1b2", 1.2)
    fin(26 + 4j, 8 + 1j, -7 + 21j, 20 + 20j, "cb4222", "ffad3d")
    dot(45 - 5j, 9.7, "1d3440")
    dot(45 - 5j, 8.2, "ffd56d")
    dot(45 - 5j, 6.1, "0b2836")
    dot(47 - 8j, 2.5, "fffdf3")
    dot(43 - 2j, 0.95, "9cffec")
    dot(62 - 6j, 1.1, "283533")
    restore()
