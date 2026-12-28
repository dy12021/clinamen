#pragma once
#include "clock.hpp"
struct Bloom {
    V p;
    float r, at, span, angle, tilt;
    int type;
};

// Centre, scale, first motion (s), span (s), yaw, tilt and enamel family. The fifth is the largest flower.
const Bloom blooms[] = {{{-309, -98, 61}, 148, 1.96f, 1.84f, -.27f, -.22f, 0},
                        {{320, -73, 62}, 158, 3.18f, 1.91f, .35f, -.19f, 0},
                        {{-293, 270, 35}, 121, 4.31f, 1.83f, -.39f, -.32f, 1},
                        {{283, 292, 39}, 113, 5.21f, 1.85f, .28f, -.37f, 1},
                        {{0, 94, 91}, 205, 6.21f, 2.66f, -.04f, -.105f, 2}};
void leaf(F f, float l, float w, float curve) {
    auto surface = [&](float u, float v) {
        float side = 2 * v - 1, ww = powf(max(.0001f, sinf(pi * u)), .83f);
        return f(w * side * ww + u * u * curve, l * u,
                 .106f * l * sinf(pi * u) +
                     w * ww * (.65f * side * side - .26f * side + .25f) * (.22f + .76f * u));
    };
    grid(16, 8, LEAF, surface);
    auto vein = [&](float a, float r, int m) {
        tube(15, r, m, [&](float u) { return surface(u, a) + f.z * .39f; }, 5);
    };
    vein(0, .87f, BRASS);
    vein(1, .87f, GOLD);
    vein(.5f, 1.12f, GOLD);
    for (int i = 0; i < 4; i++)
        for (float s : {-1.f, 1.f}) {
            tube(
                7, .52f, BRASS,
                [&](float v) {
                    return surface(.075f + .17f * i + .254f * v, .5f + s * .437f * sm(0, 1, v)) + f.z * .39f;
                },
                4);
        }
}

// A travelling light goes from each coupling to the corresponding bud before it opens.
void stems(int id) {
    Bloom b = blooms[id];
    float s = b.p.x >= 0 ? 1.f : -1.f;
    V p = b.p - Z * 36, a, c, d;
    if (id == 4) {
        a = {0, -210, -34};
        c = {-3, -151, -4};
        d = {0, -67, 3};
    } else if (id < 2) {
        a = {s * 233, -330, -5};
        c = {s * 211, -247, 12};
        d = {s * 328, -259, 16};
    } else {
        a = {s * 95, -238, -29};
        c = {s * 68, -115, 2};
        d = {s * 123, 163, -14};
    }
    auto path = [&](float u) { return bez(a, c, d, p, u); };
    auto bent = [&](float u, float k) {
        V v = path(u);
        V n = norm(cross(path(u + .001f) - path(u - .001f), Z));
        return v + n * k;
    };
    tube(44, 9.4f, BRONZE, path, 10);
    for (float side : {-1.f, 1.f})
        tube(39, 2.4f, GOLD, [&](float u) { return bent(u, side * 8.4f) + Z * 4.9f; });
    tube(40, 4.45f, GLASSDARK, [&](float u) { return path(u) + Z * 7.4f; });
    float power = sm(b.at - .93f, b.at + .18f, t);
    F socket(a);
    ring(socket, 0, 13.f, -8, 7, BRONZE, 16, 1.2f);
    bolt(socket.at({0, 0, 7}), 7);
    if (power > .001f) {
        tube(39, 1.58f, LAMP, [&](float u) { return path(u * power) + Z * 11.32f; });
        if (power < 1)
            spark(path(power) + Z * 13, amber * 8.f, 4.3f, 37, 54);
    }
    for (int i = 1; i <= 6; i++) {
        float u = i / 7.f;
        V v = path(u);
        V axis = norm(path(u + .001f) - path(u - .001f));
        ring(F(v, norm(cross(axis, Z)), Z, axis), 0, 11.5f, -3, 3, BRASS, 12, 1);
    }
    if (id == 4) {
        for (float a : {-1.f, 1.f}) {
            tube(
                8, 2.77f, GOLD,
                [&](float u) {
                    return bez({0, -190, 0}, {3 * a, -180, 1}, {17 * a, -173, 1}, {25 * a, -164, 2}, u);
                },
                7);
            leaf(F({22 * a, -166, 2}).rz(a * -.95f).ry(a * .36f), 150, 29, a * 13);
            leaf(F({8 * a, -138, -3}).rz(a * -.16f).ry(a * .17f), 201, 31, a * 7);
        }
    } else if (id < 2) {
        leaf(F(path(.28f)).rz(-1.14f * s).ry(.48f * s), 171, 37, 16 * s);
        leaf(F(path(.54f)).rz(-.95f * s).ry(-.16f * s), 206, 45, 4 * s);
        leaf(F(path(.39f)).rz(1.13f * s).ry(.3f * s), 118, 23, -12 * s);
    } else {
        leaf(F(path(.66f)).rz(-.97f * s).ry(.29f * s), 194, 39, 30 * s);
        leaf(F(path(.83f)).rz(-1.55f * s).ry(.09f * s), 208, 37, -8 * s);
        leaf(F(path(.74f)).rz(.32f * s).ry(.32f * s), 178, 35, 4 * s);
        leaf(F(path(.83f)).rz(.085f * s).ry(-.28f * s), 199, 37, -26 * s);
        auto tendril = [&](float u) {
            return bez(path(.52f), V(s * 330, 76, 9), V(s * 484, 19, 12), V(s * 434, 236, -8), u);
        };
        tube(31, 3.2f, GOLD, tendril);
        leaf(F(tendril(.68f)).rz(-.74f * s).ry(.43f * s), 124, 19, -11.f * s);
        tube(46, 2.5f, BRASS, [&](float u) {
            return tendril(1) +
                   V(s * (cosf(u * tau * 1.3f) - 1), sinf(u * tau * 1.3f), 0) * (39.f - 29.f * u) -
                   V(u * 29.f * s, 0, 0);
        });
    }
}

// A shell sweeps a curved spine. Its tangent sets the plane of the transverse camber and twist.
struct Petal {
    F f;
    float r, o, base, w, tilt, curl, twist;
    int row, style;
    V operator()(float u, float v) const {
        float z = 2 * v - 1, k = 1 - u;
        float a0 = base, a1 = lerp(.344f, .42f, o), a2 = lerp(.303f, .82f, o), a3 = lerp(.024f, 1.f, o);
        float y = a0 * k * k * k + 3 * a1 * u * k * k + 3 * a2 * u * u * k + a3 * u * u * u;
        float h0 = .004f, h1 = lerp(.175f, .114f + tilt * .12f, o), h2 = lerp(.52f, .175f + tilt * .63f, o),
              h3 = lerp(.762f, .013f + tilt, o);
        float h = h0 * k * k * k + 3 * h1 * u * k * k + 3 * h2 * u * u * k + h3 * u * u * u;
        float dy = (a1 - a0) * k * k + 2 * (a2 - a1) * u * k + (a3 - a2) * u * u;
        float dh = (h1 - h0) * k * k + 2 * (h2 - h1) * u * k + (h3 - h2) * u * u;
        float inv = 1 / sqrtf(dh * dh + dy * dy + .000001f);
        float s1 = max(0.f, sinf(pi * powf(u, 1.36f)));
        float shape = style == 0 ? powf(s1, .83f) : style == 2 ? powf(s1, .62f) : sqrtf(s1);
        float width = w * (.80f * o * shape + .20f * o * (1 - u) + .064f * o * sin(pi * u) +
                           (.022f + .106f * sinf(pi * u) + .16f * (1 - u)) * (1 - o));
        width += w * (1 - o) * .265f * powf(max(0.f, sinf(pi * u)), .68f);
        float wave = (.26f * z * z - .061f * cosf(3.61f * z) + .084f * sinf(8.07f * z) * z * z +
                      (.31f + .16f * twist) * z) *
                     width;
        wave += curl * u * u * o + .016f * sin(pi * u) * o;
        float x = width * z + o * twist * .067f * u * u;
        if (style == 1)
            h += .013f * o * pow8(u) * cosf(z * 5.f);
        return f(x * r, (y - wave * dh * inv) * r, (h + wave * dy * inv) * r);
    }
};

// The enamel, brass rim and inlays all follow the same surface, even while the spine unfolds.
void petal(const Petal &p, int color, bool detail) {
    int nl = detail ? 23 : 17, nw = detail ? 12 : 9;
    grid(nl, nw, color, p);
    auto trace = [&](float u, float v) {
        V q = p(u, v);
        V a = p(min(1.f, u + .005f), v) - p(max(0.f, u - .005f), v);
        V b = p(u, v + .006f) - p(u, v - .006f);
        return q + norm(cross(b, a)) * .42f;
    };
    float w = clamp(.0073f * p.r, .57f, 1.6f);
    for (float side : {0.f, 1.f}) {
        tube(nl, w, GOLD, [&](float u) { return p(u, side); }, 6);
        tube(
            nl - 2, w * .39f, BRASS,
            [&](float u) { return trace(u * .928f + .02f, lerp(side, .5f, .145f + .041f * cosf(tau * u))); },
            4);
    }
    tube(nl, w * .57f, PALE, [&](float u) { return trace(u * .86f + .017f, .5f); }, 5);
    for (float side : {-1.f, 1.f}) {
        int n = detail ? 3 : 2;
        for (int i = 0; i < n; i++) {
            float a = .129f + i * .169f;
            tube(
                9, w * .43f, GOLD,
                [&](float u) {
                    return trace(a + u * (.47f - i * .057f), .5f + side * (.356f - i * .069f) * sm(0, 1, u));
                },
                4);
        }
    }
    if (detail || p.row == 0) {
        V pos = trace(.754f, .5f), x = norm(trace(.754f, .69f) - pos), y = norm(trace(.816f, .5f) - pos);
        F g(pos, x, y, norm(cross(x, y)));
        float r = p.r;
        diamond(g, .030f * r, .076f * r, .019f * r, GOLD);
        diamond(g.at({0, 0, .014f * r}), .016f * r, .044f * r, .014f * r,
                p.style == 0   ? EMERALD
                : p.style == 1 ? RUBY
                               : GEM);
        bead(trace(.867f, .5f), w * 1.58f, PALE, 7);
    }
}

// Each whorl starts slightly later. Hinges rise first, then the central jewel and stamens.
void flower(int id) {
    Bloom b = blooms[id];
    float r = b.r, z = (t - b.at) / b.span, open = sm(0, 1, z), power = sm(.01f, .93f, z);
    float a = b.angle * (.57f + .81f * (1 - open)),
          pitch = b.tilt * .73f - .61f * (1 - open) + .025f * sinf(t * 1.6f + id);
    F f = F(b.p).ry(a).rx(pitch).rz((id % 2 ? -1 : 1) * (.66f * open + .103f * spin) + .8f * id);
    F base = F(b.p - Z * 23);
    gear(base.p, id == 4 ? 31 : 20, r * .432f, -.23f * spin - open * .78f, 0, BRASS);
    ring(f, 0, r * .297f, -r * .166f, -r * .03f, BRONZE, 48, r * .019f);
    torus(f, r * .291f, .017f * r, -r * .024f, GOLD, 48, 6);
    bool hero = id == 4;
    int rows = hero ? 3 : 2;
    for (int row = 0; row < rows; row++) {
        int n = hero ? (row == 0 ? 12 : row == 1 ? 10 : 8) : (row == 0 ? 9 : 7);
        float rr = r * (row == 0 ? 1.f : row == 1 ? .785f : .553f);
        int pigment = b.type == 0   ? (row ? JADE : TEAL)
                      : b.type == 1 ? (row ? CORAL : RED)
                                    : (row == 0   ? IVORY
                                       : row == 1 ? ROSE
                                                  : CORAL);
        for (int j = 0; j < n; j++) {
            float ph = tau * j / n + .23f * row, var = .37f * sinf(j * 31.994f + id * .417f + row * .93f);
            float delay = .121f * row + .089f * (.5f + .5f * sinf(ph * 2 + id)) + .056f * (j / (float)n);
            float o = sm(delay, delay + (hero ? .65f : .694f), z);
            float bounce = .081f * expf(-sq((z - delay - .715f) * 9.f)) * sinf((z - delay - .685f) * 21);
            float angle = ph + (.15f - .15f * o) * (row % 2 ? -1 : 1) + .043f * var;
            F g = f.rz(angle).at({0, 0, row * .047f * r});
            Petal pet{g,
                      rr * (1 + var * .09f),
                      o,
                      .132f,
                      (.872f + .143f * (1 - o)) * tanf(pi / n),
                      .021f + row * .23f + .058f * var,
                      bounce + .047f * var + .017f * sinf(t * 1.15f + ph * 2),
                      .49f + var,
                      row,
                      b.type};
            petal(pet, pigment, hero);
            if (row == 0) {
                F pivot = g.at({0, .213f * r, -.01f * r}).ry(pi / 2);
                ring(pivot, 0, .031f * r, -.047f * r, .047f * r, BRASS, 10, .4f);
                rod(g(0, .24f * r, -.052f * r), pet(.48f, .5f) - g.z * .017f * r, .014f * r, PALE, 6);
                if (o > .56f) {
                    float k = sm(.54f, .83f, o) * pow8(.5f + .5f * cosf(t * 3.7f + ph * 2 + id));
                    spark(pet(.869f, .5f) + g.z * 1.8f, candle * (1.3f * k), 1.92f, 6 + 6 * k, 32 * k);
                }
            }
        }
    }
    float coro = sm(.469f, .947f, z), ax = r * (.083f + .157f * coro);
    if (z > .235f) {
        F hub = f.at({0, 0, ax}).rz(-.36f * spin - 1.56f * power);
        ring(hub, 0, .176f * r, -.123f * r, .029f * r, BRASS, 47, .011f * r);
        torus(hub, .167f * r, .013f * r, .036f * r, PALE, 48, 6);
        for (int j = 0; j < (hero ? 24 : 16); j++) {
            float ph = tau * j / (hero ? 24 : 16);
            F stalk = hub.rz(ph);
            float k = (j % 2 ? .068f : .135f) * r * coro, kk = (j % 2 ? .095f : .034f) * r * coro;
            V aa = stalk(0, .142f * r, -.018f * r), bb = stalk(0, .141f * r + k, .039f * r + kk);
            tube(
                7, .0058f * r, GOLD,
                [&](float u) { return bez(aa, aa + stalk.z * .072f * r, bb - stalk.z * .057f * r, bb, u); },
                5);
            bead(bb, .0205f * r, j % 2 ? PEARL : GOLD, 8);
            if (coro > .35f)
                spark(bb + stalk.z * r * .016f, amber * (.4f + .6f * cosf(3 * t + ph * 3)) * coro, 2.f, 9.f,
                      6.f);
        }
        jewel(hub.at({0, 0, .033f * r}), .118f * r, b.type == 2 ? GEM : b.type == 0 ? GEM : PEARL, true);
        float k = expf(-sq((z - .897f) * 6.19f));
        spark(hub(0, 0, .133f * r), candle * ((1.9f + 6.6f * k) * coro), .042f * r, .49f * r,
              .27f * r + .62f * k * r);
        spark(hub(0, 0, .138f * r), amber * (.76f * coro), .138f * r, .52f * r, 0);
    }
    if (hero && z > .63f) {
        float glow = expf(-sq((z - .906f) * 6.2f));
        for (int j = 0; j < 12; j++) {
            float a = tau * j / 12 + spin * .24f;
            float rr = (.76f + sm(.64f, 1.25f, z) * .614f) * r;
            V q = f(polar(a, rr, r * .225f));
            float k = sm(.68f, .96f, z) * sm(1.28f, .92f, z);
            spark(q, candle * (2.8f * k), 2.6f, 18.f, 26.f);
        }
        spark(f(0, 0, r * .419f), candle * (.42f * glow), r * .09f, r * 1.64f, r * 1.7f);
    }
    for (int j = 0; j < (hero ? 132 : 42); j++) {
        int key = id * 2419 + j * 77 + 433;
        float dt = t - b.at - .42f * b.span - rnd(key) * .98f * b.span;
        float life = dt / (1.19f + .95f * rnd(key + 2));
        if (life <= 0 || life >= 1)
            continue;
        float th = rnd(key + 4) * tau + life * .32f, rad = (.12f + life * (.64f + 1.62f * rnd(key + 3))) * r;
        V p = f(polar(th, rad, r * (.3f + life * .33f))) + Y * (104 * life * life);
        float k = sm(0, .19f, life) * sm(1, .28f, life) * (.4f + .6f * sq(sinf(7 * t + th * 3)));
        spark(p, candle * (4.02f * k), 1.31f + 2.13f * rnd(key + 5), 9.f * k, j % 11 ? 0.f : 35.f * k);
    }
}

// Deterministic particles in world space give parallax during the pullback.
void atmosphere() {
    for (int i = 0; i < 1270; i++) {
        int key = i * 1781;
        float x = (rnd(key + 147) - .5f) * 1730, y = (rnd(key + 2) - .5f) * 1720,
              z = (rnd(key + 3) - .61f) * 1130;
        x += sinf(.57f * t + key * .012f) * 26 - 5 * t;
        y += t * (4 + 11 * rnd(key + 6)) + cosf(.43f * t + i * .93f) * 14;
        V p(x, y, z);
        float blink = .19f + .81f * sq(.5f + .5f * sinf(t * 1.86f + i * 6.74f));
        float r = .66f + 2.06f * sq(rnd(key + 9));
        float warm = .23f + .87f * rnd(key + 10);
        spark(p, mix(ice, candle, warm) * blink * (r > .92f ? 3.47f : 1.74f), r, r * 3.8f,
              r > 1.90f ? 11.f : 0.f);
    }
}
