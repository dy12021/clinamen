#pragma once
#include <algorithm>
#include <array>
#include <vector>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cmath>
#include <string>
#include <functional>
using namespace std;
using U32 = uint32_t;
constexpr float pi = 3.14159265358979f, tau = pi * 2, deg = pi / 180;
inline float sq(float x) {
    return x * x;
}
inline float sat(float x) {
    return min(1.f, max(0.f, x));
}
inline float sm(float a, float b, float x) {
    float y = sat((x - a) / (b - a));
    return y * y * (3 - 2 * y);
}
inline float frac(float x) {
    return x - floorf(x);
}
inline float lerp(float a, float b, float x) {
    return a + (b - a) * x;
}
inline float fastsq(float x) {
    x *= x;
    return x * x;
}
inline float pow8(float x) {
    return sq(fastsq(x));
}
inline U32 hash32(U32 i) {
    i ^= i >> 16;
    i *= 0x7feb352d;
    i ^= i >> 15;
    i *= 0x846ca68b;
    i ^= i >> 16;
    return i;
}
inline float rnd(int key) {
    return (hash32(uint32_t(key)) >> 8) * (1.f / 16777216.f);
}
inline float noise(float x, float y) {
    int i = (int)floorf(x), j = (int)floorf(y);
    float f = x - i, g = y - j;
    f = f * f * (3 - 2 * f);
    g = g * g * (3 - 2 * g);
    U32 k = U32(i) * 17363 + U32(j) * 533611;
    return lerp(lerp(rnd(k), rnd(k + 17363), f), lerp(rnd(k + 533611), rnd(k + 533611 + 17363), f), g);
}
struct V {
    float x, y, z;
    V() : x(0), y(0), z(0) {}
    V(float X, float Y, float Z) : x(X), y(Y), z(Z) {}
    V operator+(V b) const { return {x + b.x, y + b.y, z + b.z}; }
    V operator-(V b) const { return {x - b.x, y - b.y, z - b.z}; }
    V operator-() const { return {-x, -y, -z}; }
    V operator*(float s) const { return {x * s, y * s, z * s}; }
    V operator/(float s) const { return *this * (1 / s); }
    V operator*(V b) const { return {x * b.x, y * b.y, z * b.z}; }
    V &operator+=(V b) {
        x += b.x;
        y += b.y;
        z += b.z;
        return *this;
    }
};
const V X(1, 0, 0), Y(0, 1, 0), Z(0, 0, 1), O(0, 0, 0), white(1, 1, 1);
inline V operator*(float s, V b) {
    return b * s;
}
inline V mix(V a, V b, float k) {
    return a + (b - a) * k;
}
inline float dot(V a, V b) {
    return a.x * b.x + a.y * b.y + a.z * b.z;
}
inline float len(V v) {
    return sqrtf(dot(v, v));
}
inline V norm(V v) {
    return v * (1 / sqrtf(dot(v, v) + 1e-18f));
}
inline V cross(V a, V b) {
    return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x};
}
inline V polar(float a, float r = 1, float z = 0) {
    return {r * cosf(a), r * sinf(a), z};
}
inline V bez(V a, V b, V c, V d, float t) {
    float k = 1 - t;
    return a * (k * k * k) + b * (3 * k * k * t) + c * (3 * k * t * t) + d * (t * t * t);
}

// Local orthonormal frame. at() takes a local offset, rotations are about local axes.
struct F {
    V p, x, y, z;
    F(V P = O, V A = X, V B = Y, V C = Z) : p(P), x(A), y(B), z(C) {}
    V dir(V v) const { return x * v.x + y * v.y + z * v.z; }
    V operator()(V v) const { return p + dir(v); }
    V operator()(float a, float b, float c) const { return p + dir({a, b, c}); }
    F at(V v) const { return {(*this)(v), x, y, z}; }
    F rz(float a) const {
        float c = cosf(a), s = sinf(a);
        return {p, x * c + y * s, y * c - x * s, z};
    }
    F rx(float a) const {
        float c = cosf(a), s = sinf(a);
        return {p, x, y * c + z * s, z * c - y * s};
    }
    F ry(float a) const {
        float c = cosf(a), s = sinf(a);
        return {p, x * c - z * s, y, z * c + x * s};
    }
};

// Material IDs are kept in the G-buffer and interpreted after hidden-surface removal.
enum Mat {
    NONE,
    NIGHT,
    BRONZE,
    BRASS,
    GOLD,
    PALE,
    STEEL,
    BLACK,
    GLASSDARK,
    WINDOW,
    GLOW,
    LAMP,
    RED,
    TEAL,
    IVORY,
    CORAL,
    JADE,
    PEARL,
    GEM,
    EMERALD,
    SAPPHIRE,
    RUBY,
    ROSE,
    CHROME,
    EDGEGLOW,
    LEAF,
    INK,
    GLASSBLUE,
    DIALGOLD,
    DIALEDGE
};
struct Vertex {
    V p, n;
    float u = 0, v = 0;
};
struct Tri {
    int a, b, c, m;
};
vector<Vertex> verts;
vector<Tri> tris;
struct Star {
    V p, c;
    float r, glow, star;
};
vector<Star> flares;
float t = 0, spin = 0;
void spark(V p, V col, float r, float bloom = 0, float ray = 0) {
    flares.push_back({p, col, r, bloom, ray});
}
void tri(int a, int b, int c, int m) {
    tris.push_back({a, b, c, m});
}
void quad(int a, int b, int c, int d, int m) {
    tri(a, b, c, m);
    tri(c, d, a, m);
}
void quad(Vertex a, Vertex b, Vertex c, Vertex d, int m) {
    int i = (int)verts.size();
    verts.insert(verts.end(), {a, b, c, d});
    quad(i, i + 1, i + 2, i + 3, m);
}
void face(V a, V b, V c, V d, int m) {
    V n = norm(cross(b - a, d - a));
    quad({a, n, 0, 0}, {b, n, 1, 0}, {c, n, 1, 1}, {d, n, 0, 1}, m);
}

// Sample a two-parameter surface and differentiate its mesh to obtain smooth normals.
template <class Fn> void grid(int nu, int nv, int mat, Fn fn) {
    int h = (int)verts.size();
    for (int i = 0; i <= nu; i++)
        for (int j = 0; j <= nv; j++) {
            float u = float(i) / nu, v = float(j) / nv;
            verts.push_back({fn(u, v), O, u, v});
        }
    int k = nv + 1;
    for (int i = 0; i <= nu; i++)
        for (int j = 0; j <= nv; j++) {
            int ix = h + i * k + j;
            V du = verts[ix + (i < nu ? k : 0)].p - verts[ix - (i ? k : 0)].p,
              dv = verts[ix + (j < nv)].p - verts[ix - (j > 0)].p;
            verts[ix].n = norm(cross(dv, du));
            if (i && j)
                quad(ix - k - 1, ix - k, ix, ix - 1, mat);
        }
}
void sphere(F f, float a, float b, float c, int mat, int n = 14, int k = 8) {
    int h = (int)verts.size();
    for (int i = 0; i <= k; i++) {
        float v = float(i) / k, th = pi * (v - .5f), r = cosf(th), z = sinf(th);
        for (int j = 0; j <= n; j++) {
            float u = float(j) / n;
            V d = polar(tau * u, r, z);
            verts.push_back({f(d * V(a, b, c)), norm(f.dir(d * V(1 / a, 1 / b, 1 / c))), u, v});
            int l = int(verts.size()) - 1;
            if (i && j)
                quad(l - n - 2, l - n - 1, l, l - 1, mat);
        }
    }
}
void bead(V p, float r, int m, int n = 10) {
    sphere(F(p), r, r, r, m, n, max(4, n / 2));
}

// Transport a cross section along a space curve. The radius can vary with arc position.
template <class Fn, class R> void cord(int nk, int nv, int mat, Fn fn, R radius, float off = 0) {
    int h = int(verts.size());
    V ref = Z;
    for (int i = 0; i <= nk; i++) {
        float u = float(i) / nk;
        V p = fn(u), dir = norm(fn(min(1.f, u + .001f)) - fn(max(0.f, u - .001f)));
        if (fabsf(dot(ref, dir)) > .97f)
            ref = fabsf(dir.x) < .7f ? X : Y;
        V left = norm(cross(dir, ref)), up = norm(cross(left, dir));
        ref = up;
        float r = radius(u);
        for (int j = 0; j < nv; j++) {
            float a = tau * j / nv + off;
            V d = cosf(a) * left + sinf(a) * up;
            verts.push_back({p + r * d, d, u, float(j) / nv});
            if (i > 0) {
                int ai = h + i * nv + j, bi = h + i * nv + (j + 1) % nv;
                quad(ai - nv, bi - nv, bi, ai, mat);
            }
        }
    }
}
template <class Fn> void tube(int nk, float r, int m, Fn fn, int nv = 7) {
    cord(nk, nv, m, fn, [=](float) { return r; });
}
void rod(V a, V b, float r, int m, int n = 8) {
    tube(1, r, m, [=](float v) { return mix(a, b, v); }, n);
}
void torus(F f, float r, float w, float z, int m, int n = 64, int nv = 8) {
    tube(n, w, m, [=](float u) { return f(polar(u * tau, r, z)); }, nv);
}

// Annular solid with a bevel on each visible rim. A zero inner radius creates a disk.
void ring(F f, float a, float b, float back, float front, int mat, int n = 72, float bevel = 1,
          int side = -1) {
    if (side < 0)
        side = mat;
    float k = min(bevel, min((b - a) * .35f, (front - back) * .4f));
    V b0 = O, b1 = O;
    for (int j = 0; j < n; j++) {
        V d0 = f.dir(polar(tau * j / n)), d1 = f.dir(polar(tau * (j + 1) / n));
        auto part = [&](float r1, float z1, float r2, float z2, V n0, V n1, int m) {
            float u0 = float(j) / n, u1 = float(j + 1) / n;
            quad({f.p + d0 * r1 + f.z * z1, n0, u0, 0}, {f.p + d1 * r1 + f.z * z1, n1, u1, 0},
                 {f.p + d1 * r2 + f.z * z2, n1, u1, 1}, {f.p + d0 * r2 + f.z * z2, n0, u0, 1}, m);
        };
        part(a + (a > 0 ? k : 0), front, b - k, front, f.z, f.z, mat);
        part(b - k, front, b, front - k, norm(d0 + f.z), norm(d1 + f.z), mat);
        part(b, front - k, b, back, d0, d1, side);
        if (a > 0) {
            part(a, front - k, a + k, front, norm(f.z - d0), norm(f.z - d1), mat);
            part(a, back, a, front - k, -d0, -d1, side);
        }
        part(b, back, a, back, -f.z, -f.z, side);
    }
}
void box(F f, float x, float y, float z, int m) {
    V a = f.x * x, b = f.y * y, c = f.z * z, p = f.p;
    auto sides = [&](V u, V v, V w) {
        for (float d : {1.f, -1.f})
            face(p + u * d - v - w, p + u * d + v - w, p + u * d + v + w, p + u * d - v + w, m);
    };
    sides(a, b, c);
    sides(b, c, a);
    sides(c, a, b);
}
void diamond(F f, float x, float y, float z, int m) {
    for (float a : {-1.f, 1.f})
        for (float b : {-1.f, 1.f}) {
            V u = f.p + f.x * (a * x), v = f.p + f.y * (b * y), w = f.p + f.z * z,
              n = norm(cross(u - w, v - w));
            int i = int(verts.size());
            verts.insert(verts.end(), {{u, n}, {v, n}, {w, n}});
            tri(i, i + 1, i + 2, m);
        }
}
