"""Regenerate the original 60 fps backgrounds with Pillow and FFmpeg."""

from pathlib import Path
import math, colorsys, subprocess
from PIL import Image, ImageDraw

NAMES = ["orbit", "weave", "pulse", "maze", "petals", "cascade", "spiral"]


def draw(index, i):
    a = math.tau * i / 240
    im = Image.new("RGB", (640, 640), "#080c19")
    d = ImageDraw.Draw(im)

    def pt(r, theta):
        return 320 + math.cos(theta) * r, 320 + math.sin(theta) * r

    def color(j, v=1):
        return tuple(
            int(x * 255)
            for x in colorsys.hsv_to_rgb(
                (0.48 + 0.11 * index + 0.013 * j + 0.04 * math.sin(a)) % 1, 0.69, v
            )
        )

    def dot(x, y, r, c):
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)

    for j in range(25):
        r = 44 + 10 * j
        phase = a + j * 0.18
        c = color(j)
        if index == 0:
            deg = math.degrees(a * (1 + j % 2) + j * 0.34)
            d.arc((320 - r, 320 - r, 320 + r, 320 + r), deg, deg + 255, fill=c, width=5)
            dot(*pt(r - 2, math.radians(deg)), 4, "white")
        elif index == 1:
            d.line(
                [
                    (
                        x,
                        320
                        + (j - 12) * 14
                        + 112 * math.cos(x / 87 + phase)
                        + 54 * math.sin(x / 47 - a),
                    )
                    for x in range(0, 649, 4)
                ],
                fill=c,
                width=4,
            )
        elif index == 2:
            radius = (j * 13 + i * 325 / 240) % 325
            for k in range(14):
                dot(
                    *pt(radius, k * math.tau / 14 + a + radius / 85), 1 + radius / 47, c
                )
        elif index == 3:
            theta = math.sin(phase) * 0.7 + math.pi / 4
            points = [pt(r * 1.14, theta + k * math.pi / 2) for k in range(5)]
            d.line(points, fill=c, width=4)
        elif index == 4:
            d.line(
                [
                    pt(
                        r * (0.75 + 0.23 * math.sin(t * math.pi / 15 + phase)),
                        t * math.pi / 90 + a,
                    )
                    for t in range(181)
                ],
                fill=c,
                width=4,
            )
        elif index == 5:
            x = 20 + j * 25
            y = 100 + 400 * abs(math.sin(phase))
            for k in range(9):
                dot(x, y - k * 17, 10 - k * 0.8, color(j, 1 - k * 0.1))
        else:
            for k in range(6):
                theta = a + math.tau * k / 6 + j * 0.29
                dot(*pt(r + 15 * math.sin(phase), theta), 3 + j * 0.37, c)
    return im


def build():
    Path("motion").mkdir(exist_ok=True)
    for index, name in enumerate(NAMES):
        with subprocess.Popen(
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
                "640x640",
                "-r",
                "60",
                "-i",
                "-",
                "-vcodec",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "20",
                "-pix_fmt",
                "yuv420p",
                f"motion/{name}.mp4",
            ],
            stdin=subprocess.PIPE,
        ) as proc:
            for i in range(240):
                proc.stdin.write(draw(index, i).tobytes())
        if proc.returncode:
            raise RuntimeError(name)


if __name__ == "__main__":
    build()
