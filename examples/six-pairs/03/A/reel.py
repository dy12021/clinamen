"""Kingfisher • a ten-second silent film made of animated cubic paths.

python reel.py --stills 0 42 92 107 137 156 198 213 236 299
python reel.py --render --workers 3 --scale 2 --shutter
"""

import os

for v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[v] = "1"
import argparse, subprocess, time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from ink import *
from movement import camera
from landscape import draw_sky, river, haze
from grove import reeds, falling, canopy, perch
from depth import depths, waterline, plankton
from water import splash, water_edge, rings, runoff, wake
from bird import bird
import ink

SIZE = 1200
KEYS = (0, 38, 56, 80, 102, 114, 132, 146, 158, 174, 190, 202, 212, 223, 240, 269, 299)


def focus(cam, zoom):
    save(600 + 600j, 0, zoom)
    save(-cam)


def release():
    restore()
    restore()


def background(f, cam, zoom, cut):
    s = begin(SIZE, bg="1b7180")
    focus(cam, zoom)
    draw_sky(f, cam)
    river(f, cam)
    reeds(f, cam, False)
    depths(f, cam, cut)
    release()
    raw = np.asarray(image(s))
    sigma = 1.38 + 0.66 * step(82, 115, f) * step(214, 186, f)
    lens = cv2.GaussianBlur(raw, (0, 0), sigma)
    return skia.Image.fromarray(lens)


def wing_exposure(f, scale):
    """Finite shutter on the fast strokes, integrated in premultiplied colour."""
    old = ink.C
    out = None
    total = 0.0
    for dt, w in ((0, 0.28), (-0.023, 0.22), (0.023, 0.22), (-0.046, 0.14), (0.046, 0.14)):
        sub = begin(SIZE, scale=scale)
        focus(*camera(f + dt))
        bird(f + dt)
        release()
        frame = np.asarray(image(sub))
        if out is None:
            out = frame
        else:
            out = cv2.addWeighted(out, total / (total + w), frame, w / (total + w), 0)
        total += w
    im = skia.Image.fromarray(out, alphaType=skia.AlphaType.kPremul_AlphaType)
    ink.C = old
    ink.C.save()
    ink.C.resetMatrix()
    paste(im, 0, 0)
    ink.C.restore()


def exposure(f, scale=1, shutter=False):
    cam, zoom = camera(f)
    cut = waterline(f, cam)
    bg = background(f, cam, zoom, cut)
    s = begin(SIZE, scale=scale)
    paste(bg, 0, 0)
    focus(cam, zoom)
    haze(f, cam)
    plankton(f, cam, False)
    falling(f, cam, False)
    perch(f, cam)
    rings(f, cam, False)
    wake(f, cam, False)
    splash(f, cam, False)
    runoff(f, cam, False)
    falling(f, cam, True)
    if shutter and (45 <= f <= 78 or 201 <= f < 299):
        wing_exposure(f, scale)
    else:
        bird(f)
    if cam.imag > -623:
        clip(cut)
        rect(
            cam.real - 721,
            -36,
            1442,
            1230,
            lin(
                -21j,
                963j,
                alpha("efffc0", 0.13),
                alpha("04c8c4", 0.08),
                alpha("048393", 0.16),
                alpha("064467", 0.35),
            ),
        )
        restore()
    water_edge(f, cam)
    rings(f, cam, True)
    wake(f, cam, True)
    splash(f, cam, True)
    runoff(f, cam, True)
    plankton(f, cam, True)
    reeds(f, cam, True)
    canopy(f, cam)
    release()
    raw = np.asarray(image(s))
    if scale != 1:
        raw = cv2.resize(raw, (SIZE, SIZE), interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(raw, cv2.COLOR_BGRA2BGR)


@lru_cache(1)
def texture():
    rng = np.random.default_rng(836)
    y, x = np.indices((SIZE, SIZE), dtype=np.float32)
    field = rng.standard_normal((SIZE, SIZE), dtype=np.float32) * 2.45
    for side, amt in ((520, 1.63), (170, 1.7), (72, 1.4), (22, 1.52), (9, 1.78)):
        tex = rng.standard_normal((side, side), dtype=np.float32)
        field += cv2.resize(tex, (SIZE, SIZE), interpolation=cv2.INTER_CUBIC) * amt
    v = ((x - 600) ** 2 + (y - 561) ** 2) / 720000
    light = np.clip(field + 2.4 - 18 * v * v, -42, 32)
    return x, y, cv2.merge([light, light, light])


def finish(frame, f):
    cam, zoom = camera(f)
    x, y, grain = texture()
    # Lens-sized ripples and sparse caustics, computed in river coordinates.
    if cam.imag > -627:
        xx = (x[::4, ::4] - 600) / zoom + cam.real
        yy = (y[::4, ::4] - 600) / zoom + cam.imag
        phase = 0.106 * f
        edge = (
            3.8 * np.sin(xx * 0.019 - f * 0.096)
            + 2.3 * np.sin(xx * 0.045 + f * 0.124)
            + 1.6 * np.sin(xx * 0.091 - f * 0.198)
        )
        submerged = np.clip((yy - edge + 2) * 0.066, 0, 1)
        q = (0.60 + np.exp(-(((yy - 5) * 0.023) ** 2)) * 3.1) * submerged
        disp = q * (np.sin(yy * 0.16 + phase) + 0.62 * np.sin(xx * 0.027 + yy * 0.079 + phase))
        dy = q * 0.64 * np.sin(xx * 0.067 + phase * 0.83)
        frame = cv2.remap(
            frame,
            x + cv2.resize(disp, (SIZE, SIZE)),
            y + cv2.resize(dy, (SIZE, SIZE)),
            cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_REFLECT,
        )
        u = xx * 0.021 + np.sin(yy * 0.037 + phase * 0.74) * 1.22
        v = yy * 0.051 + np.sin(xx * 0.018 - phase * 0.37)
        shine = (
            np.sin(u + v * 0.44 + phase * 0.31)
            + np.sin(v - 0.53 * u + phase * 0.63)
            + np.sin(v * 0.66 + u * 0.7 - phase * 0.57)
        ) * 1.1
        shine = (
            np.exp(-shine * shine * 12.0)
            * submerged
            * 8.4
            * (0.5 + 0.5 * np.sin(0.026 * xx + yy * 0.008 + phase * 0.63)) ** 2
        )
        shine = cv2.resize(shine, (SIZE, SIZE))
        frame = cv2.add(frame, cv2.merge([shine * 0.83, shine, shine * 0.83]), dtype=cv2.CV_8U)
    # A soft luminous edge around the lightest inks and a fixed paper tooth.
    glow = cv2.resize(frame, (240, 240), interpolation=cv2.INTER_AREA)
    glow = cv2.GaussianBlur(cv2.subtract(glow, (147, 147, 147, 0)), (0, 0), 2.36)
    frame = cv2.addWeighted(frame, 1.005, cv2.resize(glow, (SIZE, SIZE)), 0.108, -1.6)
    return cv2.add(frame, grain, dtype=cv2.CV_8U)


def render_one(p):
    f, scale, shutter = p
    frame = exposure(f, scale, shutter)
    return finish(frame, f)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stills", nargs="+", type=int)
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--scale", type=float, default=1)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--shutter", action="store_true")
    parser.add_argument("--output", default="film.mp4")
    opt = parser.parse_args()
    frames = list(range(300)) if opt.render else (opt.stills or KEYS)
    folder = Path("keyframes" if opt.render else "proofs")
    folder.mkdir(exist_ok=True)
    start = time.perf_counter()
    if opt.render:
        enc = subprocess.Popen(
            [
                "ffmpeg",
                "-loglevel",
                "warning",
                "-y",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "bgr24",
                "-framerate",
                "30",
                "-s",
                "1200x1200",
                "-i",
                "-",
                "-an",
                "-vf",
                "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                "-c:v",
                "libx264",
                "-profile:v",
                "high",
                "-preset",
                "slow",
                "-crf",
                "14",
                "-threads",
                "3",
                "-g",
                "60",
                "-movflags",
                "+faststart",
                "-color_primaries",
                "bt709",
                "-color_trc",
                "bt709",
                "-colorspace",
                "bt709",
                opt.output,
            ],
            stdin=subprocess.PIPE,
        )
    with ProcessPoolExecutor(max_workers=opt.workers) as pool:
        todo = {}
        for i, f in enumerate(frames):
            for frameid in frames[i : i + opt.workers * 2]:
                if frameid not in todo:
                    todo[frameid] = pool.submit(render_one, (frameid, opt.scale, opt.shutter))
            frame = todo.pop(f).result()
            if f in KEYS or not opt.render:
                cv2.imwrite(str(folder / ("f%03d.png" % f)), frame, [cv2.IMWRITE_PNG_COMPRESSION, 3])
            if opt.render:
                enc.stdin.write(frame.tobytes())
            if not opt.render or f % 10 == 0:
                print(f"frame {f:03d}   elapsed {time.perf_counter() - start:5.1f}s", flush=True)
    if opt.render:
        enc.stdin.close()
        if enc.wait() != 0:
            raise RuntimeError("FFmpeg did not complete")
    print("done", round(time.perf_counter() - start, 2), "seconds")


if __name__ == "__main__":
    main()
