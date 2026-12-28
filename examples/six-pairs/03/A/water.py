"""Surface waves, impact sheets, ballistic spray, entrained air and water shed from the plumage."""

from ink import *
from movement import body, head, tip, prey
from depth import level
import ink

EVENTS = ((1207, 92, 1), (2374, 190, -1))


def sparkle(z, r, c="fffddb", a=0.93):
    dot(z, r * 2.2, rad(z, r * 2.2, alpha(c, a * 0.61), alpha(c, 0)))
    stroke(z - r, z + r, r * 0.29, alpha(c, a))
    stroke(z - r * 1.46j, z + r * 1.46j, r * 0.27, alpha(c, a))
    dot(z, r * 0.29, alpha("ffffff", a))


def droplet(z, vel, r, a, shine=False):
    if a < 0.01 or r < 0.25:
        return
    if r < 1.75:
        dot(z, r, alpha("edffef", 0.91 * a))
        return
    save(z, degree(vel), 1)
    w = r * (1 + clamp(abs(vel) * 0.067, 0, 1.37))
    p = path(
        -w * 1.08,
        (-w * 0.4 - r * 0.16 - r * 0.91j, w * 0.42 - r * 1.19j, w * 0.78 - r * 0.54j),
        (w * 1.11 - r * 0.18j, w * 0.99 + r * 0.66j, w * 0.39 + r * 0.83j),
        (-w * 0.19 + r * 1.01j, -w * 1.08),
    )
    draw(
        p, lin(-r * 1j, r * 1j, alpha("f5ffd8", a), alpha("90ede0", 0.64 * a), alpha("2ba6ac", 0.84 * a))
    )
    draw(p, alpha("ffffed", 0.87 * a), 0.77)
    stroke(-0.48 * w - r * 0.34j, 0.64 * w - r * 0.37j, r * 0.31, alpha("fffff5", a), -0.56 * r)
    restore()
    if shine:
        sparkle(z - 0.53j * r, 2.4 * r, a=0.89 * a)


def bubble(z, r, a):
    if a <= 0.03:
        return
    if r < 2:
        dot(z, r, alpha("efffe6", a))
        return
    oval(
        z,
        r,
        r * 0.935,
        lin(
            z - 0.91j * r,
            z + 0.91j * r,
            alpha("dbfff4", 0.54 * a),
            alpha("149fa5", 0.15 * a),
            alpha("0d647d", 0.30 * a),
            alpha("b9fbe0", 0.71 * a),
        ),
    )
    oval(z, r, r * 0.935, alpha("e3fff0", 0.84 * a), max(0.62, r * 0.094))
    bean(z + (0.31 - 0.52j) * r, r * 0.37, r * 0.142, 23, alpha("ffffed", a))
    dot(z + (-0.53 - 0.41j) * r, r * 0.104, alpha("ffffdf", a))


def water_edge(f, cam):
    if abs(cam.imag) > 636:
        return
    rng = random.Random(390)
    a = cam.real - 741
    pts = [vec(x, level(x, f)) for x in (a + j * 4 for j in range(374))]
    for y, w, c, op in [
        (9, 19, "006c86", 0.33),
        (4, 9, "1d9a9e", 0.71),
        (3, 4, "ffffd9", 0.95),
        (-1, 2, "7ae9d2", 0.89),
        (11, 2, "d8ffe1", 0.65),
    ]:
        draw(spline([p + y * 1j for p in pts]), alpha(c, op), w)
    for j in range(80):
        p = pts[rng.randint(0, len(pts) - 1)]
        z = vec(p.real, level(p.real, f) + sin(f * 0.14 + j) * 5 + 4)
        b = z.real + rng.uniform(9, 66)
        t = vec(b, level(b, f) + 6)
        stroke(z, t, rng.uniform(0.63, 3.9), alpha("fffef0", 0.87), rng.uniform(-4, 3))


def rings(f, cam, front):
    if abs(cam.imag) > 642:
        return
    for x0, start, sign in EVENTS:
        dt = f - start
        if not -23 < dt < 83:
            continue
        if not front and dt < 13:
            # A broken shadow races across the upper surface.
            x = body(f)[0].real + 42
            rng = random.Random(422)
            for i in range(66):
                y = rng.uniform(-96, 0)
                z = vec(x + rng.gauss(0, 44) + sin(f * 0.4 + i) * 12, y)
                w = rng.uniform(9, 48)
                stroke(
                    z - w,
                    z + w,
                    rng.uniform(2, 6),
                    alpha("16374c", 0.35 * step(-23, -8, dt) * step(13, 0, dt)),
                )
        if dt < 0:
            continue
        for j in range(6):
            age = dt - j * 4.3
            if age < 0:
                continue
            w = 13 * age + 9
            h = w * (0.122 - 0.007 * j)
            a = step(64, 14, age) * step(0, 4, age) * (1 - 0.12 * j)
            for m in range(2):
                pts = []
                for n in range(62):
                    u = n / 61 * pi
                    x = x0 + w * cos(u)
                    y = level(x, f) * 0.61 + sin(u) * h * (1 if front else -1) + m * 5.2
                    pts.append(vec(x, y))
                draw(
                    spline(pts),
                    alpha("fffdd5" if not m else "2b9a9a", a * (0.74 if not m else 0.61)),
                    (3.6 if not m else 2.3) * step(77, 8, age),
                )
                for k in range(5):
                    n = (k * 12 + j * 3) % 52
                    draw(spline(pts[n : n + 7]), alpha("fffefa", a), 1.5)


def jet(z, tipz, dx, w, a, under=False):
    d = tipz - z
    c1 = z + d * 0.13 - dx * 1.35
    c2 = z + d * 0.84 - 0.95 * dx
    side = norm(d) * 1j
    p = path(
        z - side * w,
        (c1 - side * w * 0.71, c2 - side * w * 0.13, tipz),
        (c2 + side * w * 0.18, c1 + side * w * 0.5, z + side * w * 0.82),
    )
    draw(p, lin(z, tipz, alpha("108d97", 0.56 * a), alpha("6bdec9", 0.66 * a), alpha("ffffd7", a)))
    draw(curve(z - side * w, c1 - side * w * 0.71, c2 - side * w * 0.13, tipz), alpha("f6fff3", a), 1.72)
    draw(curve(z, c1, c2, tipz), alpha("d8fff0", a), 0.79)
    droplet(tipz, d * 0.13, 3.6, a)


def mist_sheet(x, t, side, front, scale, seed, sign):
    # A rising thin fan separates into scallops, then falls back under gravity.
    rng = random.Random(seed)
    dt = t - 1.4 * rng.random()
    if dt < 0 or dt > 43:
        return
    speed = (17 if sign > 0 else 21) * scale
    op = step(0, 2, dt) * step(40, 15, dt)
    h = max(0, speed * dt - 0.45 * dt * dt)
    if h < 3:
        return
    w = (29 + dt * 9.7) * scale + 9
    inner = x + side * (22 + dt * 0.95)
    z = vec(inner, 7 if front else -5)
    q = z + vec(side * w * 0.93, 8)
    tips = []
    for i in range(8):
        u = i / 7
        lift = (0.33 + 0.55 * sin(u * pi) ** 0.7) * rng.uniform(0.47, 1.03)
        if i == 0:
            lift = 0.11
        if i == 7:
            lift = 0.068
        tips.append(z + vec(side * w * (u + 0.22 * lift), -h * lift))
    p = start(z)
    for i, b in enumerate(tips):
        a = tips[i - 1] if i else z
        delta = b - a
        p.cubicTo(
            *xy(a + 0.09 * delta.real - side * w * 0.115 + 0.24j * h),
            *xy(b - 0.34 * delta.real - side * w * 0.057 + 0.29j * h),
            *xy(b),
        )
    p.lineTo(*xy(q))
    p.lineTo(*xy(z))
    p.close()
    draw(
        p,
        lin(
            z,
            z - 1j * h,
            alpha("12808b", 0.74 * op),
            alpha("44ddc1", 0.39 * op),
            alpha("c7ffea", 0.56 * op),
            alpha("fffed5", 0.9 * op),
        ),
    )
    for i, b in enumerate(tips):
        a = tips[i - 1] if i else z
        delta = b - a
        arc = curve(
            a,
            a + 0.09 * delta.real - side * w * 0.115 + 0.24j * h,
            b - 0.34 * delta.real - side * w * 0.057 + 0.29j * h,
            b,
        )
        draw(arc, alpha("e6fff0", op), 2.65)
        draw(arc, alpha("ffffe1", op), 0.91)
        if i and i < 7:
            src = z + vec(side * w * (i / 7) * 0.63, 0)
            jet(src, b, side * w * rng.uniform(0.02, 0.17), rng.uniform(5, 18) * op, op)
    for i in range(3):
        rise = clamp(dt / (8 + 4 * i))
        top = z + vec(side * w * (1 + 0.25 * i), -h * rng.uniform(0.52, 1.05))
        begin = lerp(z, q, 0.43 + 0.13 * i)
        jet(begin, lerp(begin, top, rise), side * w * 0.29, rng.uniform(6, 17), op)


def splash(f, cam, front):
    if abs(cam.imag) > 813:
        return
    for index, (x, t, sg) in enumerate(EVENTS):
        dt = f - t
        if dt < 0 or dt > 77:
            continue
        for side in (-1, 1):
            seed = 720 + index + side + int(front) * 4
            dist = 1 if side < 0 else 0.89
            for i, (delay, amp) in enumerate(((0, 0.63), (7, 1.12), (15, 0.85), (21, 0.65))):
                if front and i in (0, 3):
                    continue
                shift = (i - 1) * (-18 if sg == 1 else 24)
                mist_sheet(
                    x + shift,
                    dt - delay - 1.8 * int(front),
                    side,
                    front,
                    amp * dist * (0.77 if front else 1),
                    seed + 81 * i,
                    sg,
                )
        # Separate ballistic droplets carry the highlights past the lip of the crown.
        rng = random.Random(413 + index + 3 * int(front))
        for i in range(117 if front else 187):
            a = dt - rng.uniform(2, 24)
            side = rng.choice((-1, 1))
            vx = side * rng.uniform(2.8, 15.8) + (0.83 if sg < 0 else -1.29)
            vy = -rng.uniform(6.7, 23.5) * (1.15 if sg < 0 else 0.88)
            g = rng.uniform(0.71, 0.98)
            x0 = x + rng.uniform(-80, 80)
            y0 = rng.uniform(-11, 17)
            r = rng.uniform(0.85, 5.72) * (1.27 if not front else 0.87)
            if a < 0:
                continue
            px = x0 + vx * a
            py = y0 + vy * a + 0.5 * g * a * a
            if py >= 18 or abs(px - cam.real) > 760:
                continue
            strength = step(0, 2.2, a) * step(61, 34, a)
            droplet(vec(px, py), vec(vx, vy + g * a), r, strength, i % 19 == 1)
        # Whipped foam at the lower edge.
        rng = random.Random(83)
        for i in range(94):
            age = dt - rng.uniform(0, 26)
            v = rng.uniform(-10, 10)
            p = vec(x + rng.uniform(-82, 80) + v * age, rng.uniform(2, 12) + sin(f * 0.28 + i) * 9)
            r = rng.uniform(3, 15)
            if 0 < age < 19:
                a = step(0, 3, age) * step(19, 6, age)
                oval(p, r * 1.62, r * 0.54, alpha("d1fff1", 0.46 * a))
                oval(p, r * 1.62, r * 0.54, alpha("fffee9", a), 1.42)


def wake(f, cam, front):
    if f < 94 or f > 245:
        return
    rng = random.Random(517 if front else 880)
    # Burbling impact cavity.
    if f < 182:
        for i in range(85 if front else 182):
            born = rng.uniform(93, 118)
            age = f - born
            u = rng.uniform(-1, 1)
            x0 = 1200 + u * 87
            vx = rng.uniform(1, 6) + u * 3.3
            vy = rng.uniform(1, 14)
            r = rng.uniform(1.7, 12.2)
            if age < 0:
                continue
            z = vec(x0 + vx * age + 9 * sin(age * 0.13 + i), vy * age - 0.13 * age * age)
            if z.imag < 7 or abs(z - cam) > 899:
                continue
            bubble(z, r, step(0, 4, age) * step(72, 33, age) * (0.63 if front else 0.86))
    # Bubbles peeling away from the feathers follow the actual travelled curve.
    for i in range(154 if front else 405):
        born = rng.uniform(100, 213)
        age = f - born
        side = rng.choice((-1, 1))
        aft = rng.uniform(37, 207)
        offset = side * rng.uniform(46, 112)
        r = rng.uniform(0.73, 5.9) * (0.67 if front else 1.07)
        jitter = rng.uniform(0.68, 1.7)
        if age < 0 or age > 40:
            continue
        z, a = body(born)
        p = z + unit(a) * vec(-aft, offset)
        if p.imag < 5:
            continue
        p += vec(2 * age + 13 * sin(age * 0.2 + i), -jitter * age - 0.048 * age * age)
        if p.imag < 4 or abs(p - cam) > 843:
            continue
        bubble(p, r, step(0, 3, age) * step(40, 16, age) * (0.56 if front else 0.89))
    if 147 < f < 210:
        rng = random.Random(46)
        for i in range(46):
            age = f - rng.uniform(151, 166)
            r = rng.uniform(1, 5)
            x, y = rng.uniform(-5, 5), rng.uniform(-8, 3)
            if age > 0:
                p = vec(2090 + age * x, 606 + age * y - 0.045 * age * age)
                bubble(p, r, step(0, 5, age) * step(36, 17, age) * 0.76)


def runoff(f, cam, front):
    # As the bird exits, drops retain a fraction of its launch speed.
    if not 190 <= f <= 299:
        return
    rng = random.Random(32 if front else 189)
    for i in range(127 if front else 242):
        fish = i % 4 == 0
        start = rng.uniform(195, 259) if fish else rng.uniform(201, 249)
        speed = rng.uniform(0.36, 0.87)
        age = f - start
        dx = rng.uniform(-223, 61)
        dy = rng.choice((-1, 1)) * rng.uniform(12, 84)
        u = rng.uniform(-117, 46)
        r = rng.uniform(1, 5.65) * (1 if start < 227 else 0.61)
        if age < 0 or age > 56:
            continue
        z, a = body(start)
        p = z + unit(a) * vec(dx, dy)
        if fish:
            q, b, bend = prey(start)
            p = q + unit(b) * (u + 1j * bend * max(-u / 92, 0) ** 2)
        if p.imag > -3:
            continue
        vel = (body(start + 0.5)[0] - body(start - 0.5)[0]) * speed + vec(
            cos(i * 9.34) * 3, sin(i * 4) * 5.8
        )
        pos = p + vel * age + 0.43j * age * age
        if pos.imag > 3 or abs(pos - cam) > 850:
            continue
        a = step(0, 2, age) * step(45, 15, age) * step(267, 217, start)
        droplet(pos, vel + 0.86j * age, r, a, i % 14 == 0)
        if age < 7 and i % 9 == 0:
            pnow = body(f)[0] + unit(body(f)[1]) * vec(dx, dy)
            if fish:
                q, b, bend = prey(f)
                pnow = q + unit(b) * (u + 1j * bend * max(-u / 92, 0) ** 2)
            stroke(pnow, pos, r * 0.88, alpha("d5ffeb", 0.65 * a), -5)
