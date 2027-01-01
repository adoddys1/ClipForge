"""Regenerate the original 60 fps backgrounds with Pillow and FFmpeg."""

from pathlib import Path
import math, colorsys, subprocess
from PIL import Image, ImageDraw

NAMES = ["orbit", "weave", "pulse", "maze", "petals", "cascade", "spiral", "drop", "vault"]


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

    if index in (7,8):
        # Seven half-second bounces lead to a final burst at the goal.
        pos = [(110,76),(462,135),(194,201),(525,272),(238,333),(453,402),(137,483),(320,551)]
        if index == 8:
            pos = [(75,498),(145,390),(215,481),(285,331),(355,410),(425,251),(495,307),(565,150)]
        for j in range(22,0,-1):
            dot(320,320,j*22,(12,17+22-j,32+22-j))
        stage = min(7,i//30)
        for j,(x,y) in enumerate(pos):
            c = "#80ffe1" if j<=stage else "#495a80"
            d.rounded_rectangle((x-32,y+13,x+32,y+22),4,c)
            if j>stage:
                d.ellipse((x-9,y-9,x+9,y+9),outline=c,width=3)
            age = i-j*30
            if 0<=age<30:
                for k in range(28 if j==7 else 9):
                    theta = k*2.4
                    r = (7 if j==7 else 2.2)*age
                    dot(x+r*math.cos(theta),y+r*math.sin(theta)+age**2*.035,5-age*.15,color(k))
        for n in range(13,-1,-1):
            p = min(7,max(0,(i-n)/30))
            j = int(p)
            t = p-j
            x,y = pos[j]
            xx,yy = pos[min(7,j+1)]
            y += (yy-y)*t - (58 if index==7 else 87)*4*t*(1-t)
            x += (xx-x)*t
            dot(x,y,14-n*.85,"#fffacf" if not n else color(n,1-n*.055))
        return im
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


def build(start=0):
    Path("motion").mkdir(exist_ok=True)
    for index, name in enumerate(NAMES):
        if index<start: continue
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
