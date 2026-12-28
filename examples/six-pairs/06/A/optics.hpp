#pragma once
#include "geom.hpp"
int W = 1200;
float focal = 1, focusD = 0, aperture = 5, sunrise = 0;
F eye;
V key = norm(V(-.58f, .72f, .75f)), fillKey = norm(V(.76f, .51f, .37f)), rim = norm(V(.65f, .36f, -.55f));
F sun;
int sw = 1950;
float shadowScale;
float offsetX = 0, offsetY = 0;

// One continuous camera move. Focus moves from the drive to the first bloom, then to the centre.
void camera() {
    float a = sm(.34f, 4.21f, t), b = sm(1.9f, 5.75f, t), c = sm(6.65f, 10.f, t);
    float size = 421 + 520 * a + 315 * b - 101 * c;
    float turn = sm(0.f, 5.4f, t);
    float yaw = (-25 + 31 * turn - 8 * c) * deg, tilt = (-12 + 13 * turn - 5 * c) * deg,
          roll = (-14 + 15 * turn - 2 * c) * deg;
    V goal(-34 * (1 - a) - 106 * powf(sinf(pi * sm(1.f, 4.4f, t)), 2.f), -362 + 220 * a + 147 * b + 18 * c,
           40.f * (1 - b));
    F base = F(goal).ry(yaw).rx(-tilt).rz(roll);
    focal = W * 1.48f;
    float dist = size * 1.48f;
    eye = base.at({0, 0, dist});
    V fp = mix({0, -367, 22}, {-241, -110, 92}, sm(1.32f, 2.62f, t));
    fp = mix(fp, {0, 45, 105}, sm(2.62f, 4.18f, t));
    focusD = dot(eye.p - fp, eye.z);
    aperture = (6.82f - 1.76f * b) * W / 1200.f;
    sunrise = sm(3.f, 9.3f, t);
    key = norm(V(-.52f + .14f * turn, .65f, .83f));
    sun.z = key;
    sun.x = norm(cross(Y, key));
    sun.y = cross(key, sun.x);
    shadowScale = sw / 2150.f;
}
V project(V p) {
    V d = p - eye.p;
    float z = -dot(d, eye.z);
    return {.5f * W + dot(d, eye.x) * focal / z + offsetX, .5f * W - dot(d, eye.y) * focal / z + offsetY,
            1 / z};
}
V lightSpace(V p) {
    return {.5f * sw + dot(p, sun.x) * shadowScale, .5f * sw + dot(p, sun.y) * shadowScale, dot(p, sun.z)};
}
struct Pixel {
    V n;
    float u = 0, v = 0;
    int mat = 0;
};
vector<V> pts;
vector<float> depth, zmap;
vector<Pixel> gb;

// The same triangles fill an orthographic light-depth buffer and a perspective G-buffer.
template <bool SHADOW> void raster() {
    int size = SHADOW ? sw : W;
    pts.resize(verts.size());
    for (int i = 0; i < (int)verts.size(); i++)
        pts[i] = SHADOW ? lightSpace(verts[i].p) : project(verts[i].p);
    float *buf = SHADOW ? zmap.data() : depth.data();
    for (const Tri &tr : tris) {
        V a = pts[tr.a], b = pts[tr.b], c = pts[tr.c];
        if (!SHADOW && min({a.z, b.z, c.z}) <= 0)
            continue;
        int x0 = max(0, (int)ceilf(min({a.x, b.x, c.x}))),
            x1 = min(size - 1, (int)floorf(max({a.x, b.x, c.x})));
        if (x0 > x1)
            continue;
        int y0 = max(0, (int)ceilf(min({a.y, b.y, c.y}))),
            y1 = min(size - 1, (int)floorf(max({a.y, b.y, c.y})));
        if (y0 > y1)
            continue;
        V db = b - a, dc = c - a;
        float area = db.x * dc.y - dc.x * db.y;
        if (fabsf(area) < .000001f)
            continue;
        float inv = 1 / area, dx1 = dc.y * inv, dx2 = -db.y * inv, dy1 = -dc.x * inv, dy2 = db.x * inv;
        const Vertex &av = verts[tr.a], &bv = verts[tr.b], &cv = verts[tr.c];
        for (int y = y0; y <= y1; y++) {
            float f1 = dy1 * (y - a.y) + dx1 * (x0 - a.x), f2 = dy2 * (y - a.y) + dx2 * (x0 - a.x);
            for (int x = x0, i = y * size + x0; x <= x1; x++, i++, f1 += dx1, f2 += dx2) {
                float f0 = 1 - f1 - f2;
                if (f0 < -.00002f || f1 < -.00002f || f2 < -.00002f)
                    continue;
                float z = a.z + f1 * db.z + f2 * dc.z;
                if (z <= buf[i])
                    continue;
                buf[i] = z;
                if (!SHADOW)
                    gb[i] = {av.n * f0 + bv.n * f1 + cv.n * f2, av.u * f0 + bv.u * f1 + cv.u * f2,
                             av.v * f0 + bv.v * f1 + cv.v * f2, tr.m};
            }
        }
    }
}

// Small multi-tap shadow comparison to soften direct illumination.
inline float shadeAt(V p, V n) {
    V q = lightSpace(p + n * .74f);
    int x = (int)(q.x + .5f), y = (int)(q.y + .5f);
    if (x < 3 || y < 3 || x >= sw - 3 || y >= sw - 3)
        return 1;
    float b = q.z + .75f + .36f * fabsf(1 - dot(n, key));
    const float *r = &zmap[y * sw + x];
    return .125f * ((r[-sw - 1] < b) + (r[-sw + 1] < b) + (r[sw - 1] < b) + (r[sw + 1] < b) + (r[-1] < b) +
                    (r[1] < b) + (r[-sw] < b) + (r[sw] < b));
}

// A local depth test estimates contact shadows on nearby surfaces.
inline float aoAt(int x, int y, float d, V n) {
    if (x < 38 || x >= W - 38 || y < 38 || y >= W - 38)
        return 1;
    float a = 0;
    const float *buf = &depth[y * W + x];
    int offsets[] = {-2,           -2 * W,      2,           2 * W,   -5 - 4 * W, 4 - 5 * W,   5 + 4 * W,
                     -4 + 5 * W,   12 - W,      -1 - 12 * W, -12 + W, 1 + 12 * W, 17 + 21 * W, 21 - 17 * W,
                     -17 - 21 * W, -21 + 17 * W};
    for (int j = 0; j < 16; j++) {
        float z = buf[offsets[j]], k = (d * z - 1) * focal;
        float r = j < 4 ? 2.f : j < 8 ? 6.f : j < 12 ? 12.f : 27.f;
        a += sat((k - r * .32f) / r) * sat(1 - k * .004f);
    }
    return max(.32f, 1 - .063f * a);
}
inline V sky(V p) {
    float x = p.x, y = p.y;
    float haze =
        .7f * noise(x * .006f, y * .014f) + .2f * noise(x * .02f, y * .04f) + .1f * noise(x * .06f, y * .14f);
    float h = sm(-60, 680, y + 75 * (haze - .5f));
    V sky = mix(V(1.75f, .612f, .236f), V(.069f, .283f, .439f), h);
    sky = mix(sky, V(.024f, .071f, .15f), sm(450, 870, y));
    float l = sq((x - 335) * .00125f) + sq((y - 150) * .0017f);
    sky += V(1.4f, .84f, .38f) * (.34f / (.16f + l)) * (.42f + .58f * sunrise);
    float clouds = sm(.52f, .73f, haze);
    return sky * (.74f + .26f * haze) + V(.61f, .32f, .156f) * clouds;
}

// Analytic soft boxes and reflected window bands in the metal and polished enamel.
inline V env(V r, V p) {
    float x = r.x + .00143f * p.x, y = r.y + .00167f * p.y;
    float w = x + .63f * y + .23f + .11f * sinf(.7f * t);
    float h = y - .22f * x;
    float strip = sm(.20f, .03f, fabsf(w + .10f)) * sm(-.23f, .4f, h);
    float sunBand = 1 / (1 + sq(29 * (w + .13f)) + sq(3 * (h - .28f)));
    float secondary = sm(.13f, .02f, fabsf(x - .38f + .39f * y)) * sm(-.28f, .41f, y);
    float horizon = sm(.07f, .0f, fabsf(h + .29f));
    float hot = pow8(sat(dot(r, key)));
    float cold = pow8(sat(dot(r, fillKey)));
    float hl = pow8(sat(dot(r, rim)));
    return V(.013f, .024f, .069f) + V(.22f, .235f, .272f) * (.15f + sm(-.13f, .31f, h)) +
           V(1, .83f, .66f) *
               (strip * .49f + sunBand * 3.4f + hot * (1.7f + fastsq(hot) * 11) + horizon * .52f) +
           V(.34f, .70f, 1.f) * (secondary * 1.21f + cold * (.97f + pow8(cold) * 7.7f)) +
           V(1, .46f, .14f) * (hl * (2.7f + hl * 13) + sm(.23f, .02f, fabsf(.85f * x + y + .87f)) * 1.15f);
}
inline V shade(const Pixel &b, V p, V ray, float occ) {
    int m = b.mat;
    float u = b.u, v = b.v;
    if (m == WINDOW || m == GLASSBLUE) {
        float a = sqrtf(sq(p.x) + sq(p.y - 82));
        float pane = .81f + .15f * noise(p.x * .038f, p.y * .038f) + .06f * noise(p.x * .39f, p.y * .39f);
        float haze = noise(p.x * .004f, p.y * .011f);
        V skyc = mix(V(.015f, .071f, .189f), V(.026f, .294f, .483f), sm(638, -13, p.y + haze * 137));
        float ray = sm(155, 0, fabsf(p.x - .63f * p.y + 48 + 39 * sinf(.486f * t))) +
                    .67f * sm(58, 0, fabsf(p.x - .63f * p.y + 253 + 26 * sinf(.578f * t)));
        skyc =
            (skyc + V(.081f, .227f, .319f) * ray +
             V(.156f, .15f, .18f) * sm(1.35f, 0, sq((p.x - 207) / 422) + sq((p.y - 176) / 367)) * sunrise) *
            pane;
        if (m == GLASSBLUE)
            return skyc * V(.085f, .24f, .33f);
        return skyc * (.42f + .31f * sunrise) * (.59f + .41f * sm(202, 412, a));
    }
    if (m == GLOW)
        return V(4.8f, 1.92f, .35f);
    if (m == LAMP)
        return V(1.2f, .47f, .11f);
    if (m == DIALGOLD)
        return V(1.34f, .641f, .18f) * (.68f + .32f * sunrise);
    if (m == DIALEDGE)
        return V(.86f, .406f, .094f) * (.37f + .33f * sunrise);
    V view = -norm(ray), n = norm(b.n);
    if (dot(view, n) < 0)
        n = -n;
    float ndv = sat(dot(view, n)), fr = fastsq(1 - ndv);
    float sh = shadeAt(p, n), ndl = sat(dot(key, n)), nf = sat(dot(n, fillKey)), nr = sat(dot(n, rim));
    V r = n * (2 * ndv) - view;
    float speck = rnd(int(p.x * 3 + 14513) * 53 + int(p.y * 3 + 11057) * 177 + int(p.z * 4) * 13453);
    float wear = noise(p.x * .13f + p.z * .06f, p.y * .13f);
    V reflect = env(r, p), gold(1.f, .521f, .16f), body, shine;
    float spec = .96f, diff = .201f, metal = 1, emit = 0;
    switch (m) {
    case BRONZE:
        body = V(.365f, .139f, .046f);
        spec = .49f;
        break;
    case BRASS:
        body = V(.71f, .31f, .109f);
        break;
    case GOLD:
        body = V(1.f, .595f, .218f);
        spec = 1.17f;
        break;
    case PALE:
        body = V(1.f, .724f, .41f);
        spec = 1.23f;
        break;
    case STEEL:
        body = V(.31f, .36f, .39f);
        spec = .74f;
        break;
    case CHROME:
        body = V(.71f, .77f, .88f);
        spec = 1.06f;
        break;
    case BLACK:
        body = V(.024f, .026f, .039f);
        spec = .43f;
        break;
    case GLASSDARK:
        body = V(.0025f, .025f, .046f);
        spec = .16f;
        metal = 0;
        break;
    case GEM:
    case EMERALD:
    case SAPPHIRE:
    case RUBY: {
        body = m == EMERALD    ? V(.012f, .63f, .46f)
               : m == SAPPHIRE ? V(.015f, .218f, .51f)
               : m == RUBY     ? V(.64f, .016f, .047f)
                               : V(1, .32f, .028f);
        spec = .205f + fr * .7f;
        metal = 0;
        diff = .9f;
        emit = .17f + .86f * pow8(sat(dot(r, -key)));
        float facetA = tau * u * 12;
        float facet = .5f + .5f * cosf(facetA + sin(17 * v) * 1.9f);
        float bevel = sm(.48f, .65f, ndv) * sm(.969f, .83f, ndv);
        shine = body * (sq(ndv) * .224f + (.18f + 1.24f * sat(-n.y)) * (.35f + facet) * bevel);
        shine += V(.98f, .822f, .593f) * pow8(facet) * bevel * sq(sat(-n.y)) * .76f;
        break;
    }
    case TEAL:
    case RED:
    case IVORY:
    case CORAL:
    case JADE:
    case ROSE:
    case LEAF:
    case PEARL: {
        float w = 2 * v - 1;
        float vein = pow8(.5f + .5f * cosf(w * 41 + 7 * u));
        float shift = sat((u - .16f) * 1.25f + .18f * cosf(4 * w) + .076f * vein);
        if (m == TEAL)
            body = mix(V(.001f, .012f, .055f), V(.004f, .52f, .55f), shift);
        if (m == JADE)
            body = mix(V(.003f, .11f, .17f), V(.055f, .784f, .706f), shift);
        if (m == IVORY)
            body = mix(V(.375f, .136f, .088f), V(1.f, .93f, .765f), shift);
        if (m == PEARL)
            body = V(1.f, .858f, .695f);
        if (m == RED)
            body = mix(V(.098f, .003f, .029f), V(.69f, .014f, .057f), shift);
        if (m == CORAL)
            body = mix(V(.46f, .017f, .061f), V(1.f, .123f, .134f), shift);
        if (m == ROSE)
            body = mix(V(.72f, .058f, .072f), V(1.f, .451f, .347f), shift);
        if (m == LEAF)
            body = mix(V(.003f, .015f, .031f), V(.014f, .21f, .19f), shift * .77f);
        body = body * (.83f + .11f * vein + .07f * wear);
        diff = .94f;
        spec = .112f + .49f * fr;
        metal = 0;
        emit = .09f + .067f * sat(u) + .036f * vein;
        shine = V(.073f, .245f, .35f) * (fr * .47f) + body * (sat(-dot(key, n)) * .29f);
        break;
    }
    case INK:
        body = V(.004f, .011f, .022f);
        spec = .14f;
        break;
    default:
        body = V(.016f, .052f, .091f);
        spec = .37f;
        break;
    }
    V lighting = V(.082f, .119f, .224f) + V(1.f, .846f, .668f) * (.89f * sh * ndl) +
                 V(.205f, .47f, .789f) * (.51f * nf) + V(1, .52f, .17f) * (.62f * nr);
    float var = .76f + .11f * speck + .26f * wear;
    if (metal > .5f) {
        float brushed = sin((p.y * 1.42f + p.x * .37f + p.z * .5f) * 3.62f);
        var *= .95f + .07f * brushed;
    }
    V col =
        body * lighting * (diff * occ * var) +
        reflect * mix(white, mix(body, white, fr * .43f), metal) * (spec * occ * (.26f + .74f * sh) * var) +
        body * (emit * occ) + shine * occ;
    float depthFade = .19f + .81f * sm(-167.f, 26.f, p.z);
    if (m == NIGHT)
        depthFade *= .47f;
    return col * depthFade;
}

// A tapered image pyramid feeds the depth-dependent defocus and lens glow.
struct Layer {
    int w;
    vector<V> c;
    void set(int width) {
        w = width;
        c.assign(w * w, {});
    }
    V get(int x, int y) const { return c[clamp(y, 0, w - 1) * w + clamp(x, 0, w - 1)]; }
    V at(float px, float py) const {
        float x = px * w - .5f, y = py * w - .5f;
        int i = int(floorf(x)), j = int(floorf(y));
        return mix(mix(get(i, j), get(i + 1, j), x - i), mix(get(i, j + 1), get(i + 1, j + 1), x - i), y - j);
    }
    void down(const Layer &a) {
        set(a.w / 2);
        for (int y = 0; y < w; y++)
            for (int x = 0; x < w; x++) {
                int i = x * 2, j = y * 2;
                c[x + y * w] = (a.get(i, j) + a.get(i + 1, j) + a.get(i, j + 1) + a.get(i + 1, j + 1)) * .25f;
            }
    }
    void blur() {
        vector<V> tmp(w * w);
        for (int j = 0; j < 2; j++) {
            for (int y = 0; y < w; y++)
                for (int x = 0; x < w; x++) {
                    int i = x + w * y, k = j ? w : 1, h = j ? y : x;
                    auto cl = [&](int offset) { return c[i + (clamp(h + offset, 0, w - 1) - h) * k]; };
                    tmp[i] = (c[i] * 6 + (cl(-1) + cl(1)) * 4 + cl(-2) + cl(2)) * .0625f;
                }
            c.swap(tmp);
        }
    }
};

// Occlude each small source at its centre and accumulate the core, radial halo and star independently.
void addFlares(Layer &base) {
    for (const Star &s : flares) {
        V q = project(s.p);
        if (q.z <= 0 || q.x < 0 || q.y < 0 || q.x > W - 1 || q.y > W - 1)
            continue;
        float inv = depth[(int)q.x + W * int(q.y)];
        if (inv > 0 && 1 / q.z > 1 / inv + 4 + s.r * 2)
            continue;
        float r = max(.73f, s.r * focal * q.z), g = s.glow * focal * q.z, h = s.star * focal * q.z;
        float reach = max({r * 2, g * 1.6f, h});
        for (int y = max(0, int(q.y - reach)); y <= min(W - 1, int(q.y + reach + 1)); y++)
            for (int x = max(0, int(q.x - reach)); x <= min(W - 1, int(q.x + reach + 1)); x++) {
                float dx = x - q.x, dy = y - q.y, d = dx * dx + dy * dy;
                float a = sat(1 - d / (r * r));
                a = a * a;
                if (g > 0)
                    a += .24f * sq(sat(1 - d / (g * g * 2.56f))) / (1 + 18 * d / (g * g));
                if (h > 0) {
                    float ix = dx + .14f * dy, iy = dy - .14f * dx;
                    a += .89f * fastsq(sat(1 - sqrtf(d) / h)) *
                         ((1 / (1 + iy * iy * 2)) + .65f / (1 + ix * ix * 3));
                }
                base.c[x + y * W] += s.c * a;
            }
    }
}
vector<unsigned char> pixels;

// Filmic fit with a shallow display curve and subtle dither.
inline unsigned char output(float c, float v) {
    c = max(0.f, c);
    float q = (c * (2.51f * c + .03f)) / (c * (2.43f * c + .59f) + .14f);
    return (unsigned char)min(255.f, max(0.f, 255 * sqrtf(sat(q)) + v));
}
void render() {
    camera();
    depth.assign(W * W, 0);
    gb.assign(W * W, {});
    zmap.assign(sw * sw, -10000);
    raster<true>();
    raster<false>();
    Layer hi, lo[6];
    hi.set(W);
    for (int y = 0; y < W; y++)
        for (int x = 0; x < W; x++) {
            int i = x + y * W;
            float d = depth[i] ? 1 / depth[i] : 4000;
            V ray = (eye.x * (x - W * .5f - offsetX) + eye.y * (W * .5f - y + offsetY)) / focal - eye.z;
            V p = eye.p + ray * d;
            V c = depth[i] > 0 ? shade(gb[i], p, ray, aoAt(x, y, d, gb[i].n)) : sky(p);
            float fog = sm(50, -640, p.z);
            c = mix(c, V(.009f, .039f, .083f), fog * .33f);
            float shaftX = p.x - .62f * p.y - 70 - 20 * sinf(.73f * t);
            float shaft = sm(175, 0, fabsf(shaftX)) + .50f * sm(52, 0, fabsf(shaftX + 212));
            c += V(.92f, .45f, .18f) *
                 ((.006f + .049f * sunrise) * shaft * sm(-500, 500, p.y) * sat((220 - p.z) / 340));
            hi.c[i] = c;
        }
    addFlares(hi);
    for (int i = 0; i < 6; i++) {
        lo[i].down(i == 0 ? hi : lo[i - 1]);
        lo[i].blur();
    }
    pixels.resize(W * W * 3);
    for (int y = 0; y < W; y++)
        for (int x = 0; x < W; x++) {
            int i = x + y * W;
            float u = (x + .5f) / W, v = (y + .5f) / W;
            float defocus = min(5.f, log2f(1 + max(0.f, aperture * fabsf(focusD * depth[i] - 1) - .41f)));
            int k = int(defocus);
            float f = defocus - k;
            V c = mix(k ? lo[k - 1].at(u, v) : hi.c[i], lo[k].at(u, v), f);
            V glow = lo[1].at(u, v) * .039f + lo[3].at(u, v) * .035f + lo[5].at(u, v) * .034f;
            c += glow * V(1, .91f, .8f);
            float a = sq(u - .5f) + sq(v - .5f);
            c = c * (.832f * (1 - 1.32f * a)) * V(1.f, .994f, 1.036f);
            float vgrain = (rnd(i + int(t * 30) * 482731) - .5f) * 1.48f;
            pixels[i * 3] = output(c.x, vgrain);
            pixels[i * 3 + 1] = output(c.y, vgrain);
            pixels[i * 3 + 2] = output(c.z, vgrain);
        }
}
