"""Check the finished H.264 stream and build small contact sheets from decoded frames."""

import hashlib
import json
import subprocess
from pathlib import Path
import cv2
import numpy as np

cv2.setNumThreads(1)
source = Path("film.mp4")
probe = json.loads(
    subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=codec_name,codec_type,pix_fmt,width,height,duration,r_frame_rate,avg_frame_rate,nb_frames,color_space:frame=best_effort_timestamp_time",
            "-of",
            "json",
            str(source),
        ]
    )
)
assert len(probe["streams"]) == 1, "Unexpected auxiliary or audio stream"
stream = probe["streams"][0]
assert stream["codec_name"] == "h264" and stream["pix_fmt"] == "yuv420p"
assert stream["width"] == stream["height"] == 1200
assert stream["r_frame_rate"] == stream["avg_frame_rate"] == "30/1"
assert float(stream["duration"]) == 10 and int(stream["nb_frames"]) == 300
times = np.array([float(f["best_effort_timestamp_time"]) for f in probe["frames"]])
assert len(times) == 300 and np.allclose(times, np.arange(300) / 30, atol=1e-6)

selected = [0, 38, 56, 80, 95, 105, 117, 132, 145, 158, 174, 187, 195, 204, 212, 219, 225, 238, 261, 299]
overview = np.zeros((1600, 2000, 3), np.uint8)
proofs = Path("proofs")
proofs.mkdir(exist_ok=True)
allframes = np.empty((960, 1600, 3), np.uint8)
hashes = set()
diffs = []
last = None
lum = []
# Decode the actual delivered bitstream back to BT.709 RGB.
pipe = subprocess.Popen(
    [
        "ffmpeg",
        "-loglevel",
        "error",
        "-xerror",
        "-threads",
        "2",
        "-i",
        str(source),
        "-vf",
        "scale=in_color_matrix=bt709:in_range=tv,format=bgr24",
        "-f",
        "rawvideo",
        "-",
    ],
    stdout=subprocess.PIPE,
)
for i in range(300):
    raw = pipe.stdout.read(1200 * 1200 * 3)
    assert len(raw) == 1200 * 1200 * 3
    hashes.add(hashlib.sha256(raw).digest())
    a = np.frombuffer(raw, dtype=np.uint8).reshape((1200, 1200, 3))
    if i in selected:
        r, c = divmod(selected.index(i), 5)
        overview[r * 400 : (r + 1) * 400, c * 400 : (c + 1) * 400] = cv2.resize(
            a, (400, 400), interpolation=cv2.INTER_AREA
        )
    r, c = divmod(i % 60, 10)
    thumb = cv2.resize(a, (160, 160), interpolation=cv2.INTER_AREA)
    allframes[r * 160 : (r + 1) * 160, c * 160 : (c + 1) * 160] = thumb
    if i % 60 == 59:
        cv2.imwrite(
            str(proofs / ("decoded_%03d_%03d.jpg" % (i - 59, i))),
            allframes,
            [cv2.IMWRITE_JPEG_QUALITY, 95],
        )
    lum.append(float(cv2.cvtColor(thumb, cv2.COLOR_BGR2GRAY).mean()))
    if last is not None:
        diffs.append(float(cv2.absdiff(thumb, last).mean()))
    last = thumb
assert not pipe.stdout.read(1)
assert pipe.wait() == 0 and len(hashes) == 300
cv2.imwrite("contact.jpg", overview, [cv2.IMWRITE_JPEG_QUALITY, 96])
result = dict(
    stream=stream,
    unique_decoded_frames=len(hashes),
    silent=True,
    pts_max_error_s=float(np.max(np.abs(times - np.arange(300) / 30))),
    luma_min=round(min(lum), 2),
    luma_max=round(max(lum), 2),
    mean_adjacent_rgb_difference=round(float(np.mean(diffs)), 3),
    largest_motion_frames=(np.argsort(diffs)[::-1][:10] + 1).tolist(),
    file_bytes=source.stat().st_size,
    sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
)
report = json.dumps(result, ensure_ascii=False, indent=2)
print(report)
Path("check.json").write_text(report + "\n", encoding="utf-8")
