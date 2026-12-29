import math, colorsys, subprocess
from PIL import Image, ImageDraw

p = subprocess.Popen(
    [
        "./ffmpeg.exe",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "960x960",
        "-r",
        "30",
        "-i",
        "-",
        "-vcodec",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "rings.mp4",
    ],
    stdin=subprocess.PIPE,
)
for i in range(240):
    t = i / 240 * math.tau
    im = Image.new("RGB", (960, 960), "#090912")
    d = ImageDraw.Draw(im)
    for j in range(18):
        r = 139 + j * 16
        angle = (
            math.degrees(t) * (-1 if j % 6 == 0 else 1)
            + j * 13
            + 25 * math.sin(2 * t + j * 0.16)
        )
        c = tuple(
            int(255 * x)
            for x in colorsys.hsv_to_rgb(
                ((178 + j * 9 + 27 * math.sin(t)) / 360) % 1, 0.64, 1
            )
        )
        d.arc((480 - r, 480 - r, 480 + r, 480 + r), angle, angle + 310, c, 10)
    x = 480 + 112 * math.cos(3 * t)
    y = 480 + 112 * math.sin(4 * t) * math.sin(3 * t)
    d.ellipse((x - 19, y - 19, x + 19, y + 19), "white")
    p.stdin.write(im.tobytes())
p.stdin.close()
assert not p.wait()
