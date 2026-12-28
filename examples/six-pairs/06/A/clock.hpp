#pragma once
#include "geom.hpp"
const V amber(1, .437f, .092f), candle(1, .691f, .293f), ice(.213f, .8f, 1.f);
void bolt(F f, float r, bool slot = true) {
    ring(f, 0, r, -r * .16f, r * .42f, STEEL, 12, .48f);
    ring(f, 0, r * .72f, .39f * r, .59f * r, PALE, 12, .24f);
    if (slot)
        box(f.rz(.59f).at({0, 0, r * .595f}), r * .55f, r * .105f, .12f, BLACK);
}
void jewel(F f, float r, int mat, bool elaborate = false) {
    ring(f, r * .76f, r * 1.14f, -r * .1f, r * .22f, BRONZE, elaborate ? 60 : 20, .4f);
    torus(f, r, .112f * r, r * .222f, GOLD, elaborate ? 48 : 18, 6);
    sphere(f.at({0, 0, r * .18f}), .905f * r, .905f * r, .633f * r, mat, elaborate ? 38 : 12,
           elaborate ? 19 : 6);
    if (elaborate)
        for (int j = 0; j < 8; j++) {
            F g = f.rz(j * tau / 8).at({0, r * .9f, r * .343f});
            sphere(g, .063f * r, .143f * r, .086f * r, PALE, 8, 5);
        }
}

// Profile one tooth in units of circular pitch. Its planar face and bevel use distinct meshes.
void gearedRim(F f, float r, int n, float z, float d, int front, int sides) {
    float pitch = tau / n, h = pitch * r * .325f, k = h * .22f, ri = r - 2.13f * h;
    V angles[6];
    float dat[7][2] = {{-.5f, -.53f},  {-.347f, -.53f}, {-.284f, -.464f}, {-.173f, .48f},
                       {-.119f, .55f}, {.119f, .55f},   {.173f, .48f}};
    auto edge = [&](int i) {
        int ndx = (i % 9 + 9) % 9, sec = (i - ndx) / 9;
        float a = ndx < 7 ? dat[ndx][0] : ndx == 7 ? .284f : .347f;
        float b = ndx < 7 ? dat[ndx][1] : ndx == 7 ? -.464f : -.53f;
        return polar(pitch * (sec + a), r + b * h);
    };
    for (int i = 0; i < n * 9; i++) {
        V p0 = edge(i), p1 = edge(i + 1), n0 = norm(p0), n1 = norm(p1);
        V w0 = norm(cross(norm(p0 - edge(i - 1)) + norm(p1 - p0), Z)),
          w1 = norm(cross(norm(p1 - p0) + norm(edge(i + 2) - p1), Z));
        V b0 = f(p0 + Z * (z - k)), b1 = f(p1 + Z * (z - k)), a0 = f(p0 - w0 * k + Z * z),
          a1 = f(p1 - w1 * k + Z * z);
        V i0 = f(n0 * ri + Z * z), i1 = f(n1 * ri + Z * z);
        face(b0, b1, f(p1 + Z * d), f(p0 + Z * d), sides);
        face(a0, a1, b1, b0, front == BRONZE ? BRASS : GOLD);
        face(i0, i1, a1, a0, front);
        face(i0, i1, f(n1 * ri + Z * d), f(n0 * ri + Z * d), sides);
        face(f(n1 * ri + Z * d), f(n0 * ri + Z * d), f(p0 + Z * d), f(p1 + Z * d), sides);
    }
}

// Detail level 2 is the ruby drive wheel, 1 for adjacent wheels, 0 for recessed wheels.
void gear(V p, int teeth, float r, float a, int level = 1, int metal = BRASS) {
    F f = F(p).rz(a);
    float d = min(16.f, r * .14f);
    gearedRim(f, r, teeth, 0, -d, metal, metal == BRASS ? BRONZE : BLACK);
    float inner = r - (tau * r / teeth) * .65f;
    ring(f, inner - .024f * r, inner + .039f * r, -d * .93f, d * .08f, metal, teeth * 3, .68f);
    torus(f, inner + .012f * r, r * .009f, d * .11f, level > 0 ? GOLD : BRASS, teeth * 3, 6);
    int count = level == 2 ? 8 : teeth > 20 ? 7 : 5;
    for (int i = 0; i < count; i++) {
        F g = f.rz(tau * i / count);
        auto spoke = [&](float u, float sign, float z) {
            float x = r * (.118f * u * (1 - u) * 4 + sign * (.022f + .049f * (sq(2 * u - 1) + .24f)));
            return g(x, lerp(.13f * r, inner, u), z);
        };
        int slices = level == 2 ? 16 : 7;
        for (int j = 0; j < slices; j++) {
            float u = float(j) / slices, v = float(j + 1) / slices;
            face(spoke(u, -1, -1), spoke(v, -1, -1), spoke(v, 1, -1), spoke(u, 1, -1), metal);
            for (float s : {-1.f, 1.f})
                face(spoke(u, s, -1), spoke(v, s, -1), spoke(v, s, -d * .83f), spoke(u, s, -d * .83f),
                     BRONZE);
        }
        if (level > 0) {
            for (float s : {-1.f, 1.f})
                tube(slices, r * .0094f, GOLD, [&](float u) { return spoke(u, s, -1); }, 5);
            if (level == 2) {
                tube(slices, r * .012f, BRONZE, [&](float u) { return spoke(.12f + .81f * u, 0, -.23f); });
                tube(slices, r * .0067f, PALE, [&](float u) { return spoke(.12f + .81f * u, 0, 1.f); });
                tube(16, r * .011f, GOLD, [&](float u) {
                    return bez(g(.136f * r, .47f * r, -1), g(.189f * r, .65f * r, -2),
                               g(.37f * r, .53f * r, -2), g(.39f * r, .814f * r, -2), u);
                });
                bolt(g.at({0, inner + .031f * r, d * .16f}), .026f * r);
                F finial = g.at({.39f * r, .792f * r, .48f});
                bead(finial.p, .013f * r, PALE, 10);
                jewel(g.at({.112f * r, .53f * r, 1.14f}), .027f * r, RUBY);
                diamond(g.rz(pi / count).at({0, inner + .045f * r, .97f}), .053f * r, .036f * r, .012f * r,
                        GOLD);
            }
        }
    }
    ring(f, 0, r * .238f, -d * 1.9f, d * .21f, metal, 60, r * .019f);
    torus(f, r * .21f, .014f * r, .23f * d, GOLD, 48);
    ring(f, 0, r * .181f, d * .16f, d * .51f, NIGHT, 48, .018f * r);
    torus(f, r * .16f, .013f * r, d * .49f, BRASS, 48, 6);
    if (level == 2) {
        ring(f, r * .223f, r * .30f, -d * .35f, d * .45f, BRASS, 60, 1.8f);
        torus(f, .274f * r, .012f * r, .43f * d, PALE, 72);
        for (int j = 0; j < teeth; j++) {
            F h = f.rz(tau * j / teeth);
            float y = .275f * r;
            box(h.at({0, y, d * .65f}), .52f, 2.08f, .3f, BRONZE);
            F outer = h.at({0, r - .34f * tau * r / teeth, .64f});
            if (j % 3 == 0)
                diamond(outer, 3.72f, 4.33f, 1.18f, PALE);
            else
                bead(outer.p, 1.42f, BRONZE, 8);
        }
        jewel(f.at({0, 0, d * .55f}), r * .141f, RUBY, true);
        float on = sm(.13f, .89f, t);
        spark(f(0, 0, d * .59f + r * .126f), V(1, .22f, .061f) * (.28f + 2.8f * on), 3.8f, 36, 48 * on);
        for (int j = 0; j < 8; j++) {
            F h = f.rz(j * tau / 8);
            float intensity = sm(.21f + j * .089f, .62f + j * .089f, t);
            spark(h(.112f * r, .53f * r, 5.2f), amber * (.12f + intensity * 3.8f), 1.73f, 14.f, 15.f);
        }
    } else if (level == 1) {
        jewel(f.at({0, 0, d * .51f}), r * .107f, SAPPHIRE);
        if (p.z > 0) {
            torus(f, inner + .068f * r, .0053f * r, .23f, BRONZE, teeth * 3, 5);
            for (int j = 0; j < teeth; j++)
                bead(f(polar(tau * j / teeth, r - .081f * r, 1)), .012f * r, PALE, 7);
            float q = sm(p.x < 0 ? .58f : 1.91f, p.x < 0 ? 1.36f : 2.85f, t);
            spark(f(0, 0, d * .51f + r * .091f), ice * (1.43f * q), 2.41f, 17, 20 * q);
        }
    } else
        bolt(f.at({0, 0, d * .51f}), .116f * r);
}

// The five moving wheels in the front plane share one pitch. Each pair uses opposite angular velocities
// scaled by its tooth counts.
void gearTrain() {
    V core(0, -367, 15);
    float unit = 4.25f, r = 36 * unit;
    float a = -spin + .14f;
    gear(core, 36, r, a, 2);
    for (float s : {-1.f, 1.f}) {
        float axis = s > 0 ? -.197f : pi + .23f;
        int n = s > 0 ? 25 : 22;
        V p = core + polar(axis, r + unit * n);
        float b = axis + pi + (axis - a) * 36 / n + pi / n;
        gear(p, n, n * unit, b, 1, GOLD);
        float m = s > 0 ? .57f : pi - .57f;
        V q = p + polar(m, (n + 19) * unit);
        float c = m + pi + (m - b) * n / 19 + pi / 19;
        gear(q, 19, 19 * unit, c, 1, BRASS);
        gear(V(s * 510, -419, -63), 37, 151, -.64f * spin, 1, BRONZE);
        gear(V(s * 405, -163, -93), 27, 116, spin, 1, BRASS);
        gear(V(s * 587, 92, -136), 53, 217, -spin * .56f, 0, BRONZE);
        gear(V(s * 164, -256, -52), 25, 106, .72f * spin, 0, STEEL);
        gear(V(s * 224, -571, -88), 51, 208, -spin * .47f, 1, BRASS);
        gear(V(s * 403, 238, -100), 28, 118, .58f * spin, 0, BRONZE);
        for (int j = 0; j < 3; j++) {
            float x = (449 + j * 32) * s;
            rod({x, -800, -193}, {x, 760, -193}, j == 1 ? 7.f : 3.f, BRASS);
        }
    }
    gear(V(0, -367, -38), 49, 183, .36f * spin, 1, BRONZE);
    gear(V(0, -367, -95), 65, 254, -.23f * spin, 0, STEEL);
    ring(F({0, -367, -142}), 0, 312, -20, 6, INK, 120, 2);
    gear(V(-8, -141, -97), 23, 103, .74f * spin, 1, GOLD);
    gear(V(0, 91, -128), 54, 218, -.28f * spin, 1, BRONZE);
    for (float s : {-1.f, 1.f}) {
        F p = F(core).rz(s * .53f);
        tube(43, 8.f, BRONZE, [&](float u) { return p(polar(lerp(-pi * .98f, -.02f * pi, u), 227, -28)); });
    }
}

// The dial is seen from inside the tower. Markers are geometric and contain no printed characters.
void clockwork() {
    F dial({0, 82, -265});
    ring(dial, 0, 611, -78, -72, WINDOW, 184, .4f);
    ring(dial, 478, 533, -69, -65, GLASSBLUE, 152, .4f);
    ring(dial, 584, 1140, -68, -21, NIGHT, 184, 9, BRONZE);
    for (float r : {238.f, 263.f, 442.f, 455.f, 477.f, 532.f, 545.f, 577.f, 606.f, 654.f}) {
        float rr = r > 570 ? 8.f : r > 457 ? 3.5f : 1.8f;
        torus(dial, r, rr, r > 570 ? -5.f : -22.f, r == 606 ? GOLD : BRONZE, 176, 7);
    }
    ring(dial, 557, 580, -61, -9, BRONZE, 180, 2);
    for (int i = 0; i < 60; i++) {
        F f = dial.rz(i * tau / 60);
        bool hour = i % 5 == 0;
        if (hour) {
            box(f.at({0, 355, -49}), 3.5f, 209, 4.5f, BLACK);
            box(f.at({0, 350, -42}), 1.23f, 215, 2.f, BRASS);
            diamond(f.at({0, 438, -34}), 20, 40, 6, BRONZE);
            diamond(f.at({0, 438, -28}), 11, 22, 7, DIALEDGE);
            diamond(f.at({0, 438, -22}), 6, 12, 5, GLASSDARK);
            jewel(f.at({0, 566, 0}), 9, SAPPHIRE);
            F g = f.rz(pi / 12);
            tube(24, 2.f, BRONZE, [&](float u) { return g(polar(1.98f * pi * u, 56, -35) + V(0, 378, 0)); });
            box(g.at({0, 318, -54}), 1.35f, 181, 2.f, BRONZE);
        }
        box(f.at({0, 505, -20}), hour ? 6.f : 2.4f, hour ? 34.f : 13.f, 4.2f, hour ? BRASS : DIALEDGE);
        if (hour)
            diamond(f.at({0, 506, -14}), 9, 29, 7, DIALGOLD);

        // The final opening triggers a wave of light up both sides of the hour scale.
        float sweep = sm(7.51f, 9.51f, t) * 34.f, dt = sweep - fabsf(i - 30.f);
        if (dt > -.5f && i % 5 == 0) {
            float k = sm(-.5f, .5f, dt) * (.33f + expf(-.14f * dt * dt));
            spark(f(0, 511, 0), candle * (4.61f * k), 4.3f, 32.f * k, 62.f * k);
        }
        for (int j = 0; j < 3; j++) {
            auto g = f.rz(j * tau / 180);
            box(g.at({0, 567, -4}), 1.34f, j ? 4.f : 8.f, 1.6f, j ? BRASS : GOLD);
        }
    }
    for (int i = 0; i < 2; i++) {
        float angle = i ? -.515f + .105f * spin : .304f - .014f * spin;
        F hand = dial.rz(angle).at({0, 0, 15.f + i * 13});
        float l = i ? 475.f : 401.f;
        box(hand.at({0, l * .319f, 0}), 8.6f, l * .53f, 3.24f, BLACK);
        box(hand.at({0, l * .33f, 3}), 2.36f, l * .54f, 1.4f, DIALEDGE);
        diamond(hand.at({0, l * .86f, 2}), 22, l * .167f, 6, BLACK);
        diamond(hand.at({0, l * .86f, 8}), 12, l * .131f, 4, DIALGOLD);
        diamond(hand.at({0, l * .86f, 12}), 6, l * .068f, 3, BLACK);
        torus(hand.at({0, l * .704f, 0}), 18, 4.f, 4, BLACK, 32);
        torus(hand.at({0, l * .704f, 0}), 18, 1.74f, 8, DIALEDGE, 32);
        spark(hand(0, l * .991f, 4), candle * (.247f + .243f * sunrise), 2.9f, 9, 17);
    }
    F top({0, 628, -135});
    diamond(top, 32, 51, 17, BRONZE);
    diamond(top.at({0, 0, 15}), 21, 34, 9, BRASS);
    jewel(top.at({0, 0, 24}), 12, SAPPHIRE);
    for (float s : {-1.f, 1.f}) {
        for (int j = 0; j < 4; j++) {
            float x = s * (600 + 40 * j);
            rod({x, -900, -232}, {x, 900, -232}, j ? 16.f : 21.f, j % 2 ? BRONZE : NIGHT, 16);
            for (int k = 0; k < 5; k++)
                ring(F({x, -674 + 298.f * k, -232}).rx(pi / 2), 0, 25, -13, 13, BRASS, 18, 3);
        }
        for (int j = 0; j < 3; j++) {
            F arch({s * 100, 95, -170.f - 16 * j});
            tube(50, 9.f, BRONZE, [&](float u) {
                return arch(
                    polar(pi / 2 + s * (1.257f * u + asinf(100.f / (546.f + 41 * j))), 546.f + 41 * j, 0));
            });
            tube(50, 3.f, GOLD, [&](float u) {
                return arch(
                    polar(pi / 2 + s * (1.257f * u + asinf(100.f / (546.f + 41 * j))), 551.f + 41 * j, 8));
            });
        }
    }
}
