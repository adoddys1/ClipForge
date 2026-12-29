"""Local banner suggestions, based on Windows OCR and optional CLIP."""

import subprocess, tempfile, json, re
from pathlib import Path
import numpy as np
import semantic, perception

OCR = r"""
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null=[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]
$null=[Windows.Storage.Streams.IRandomAccessStream,Windows.Storage.Streams,ContentType=WindowsRuntime]
$null=[Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics.Imaging,ContentType=WindowsRuntime]
$null=[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]
$method=[System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation' + [char]96 + '1' } | Select-Object -First 1
function Wait-Result($operation,[type]$t) {
 $task=$method.MakeGenericMethod($t).Invoke($null,@($operation))
 $task.GetAwaiter().GetResult()
}
$f=Wait-Result ([Windows.Storage.StorageFile]::GetFileFromPathAsync($env:CF_FRAME)) ([Windows.Storage.StorageFile])
$s=Wait-Result ($f.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
$d=Wait-Result ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($s)) ([Windows.Graphics.Imaging.BitmapDecoder])
$b=Wait-Result ($d.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
$engine=[Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
$r=Wait-Result ($engine.RecognizeAsync($b)) ([Windows.Media.Ocr.OcrResult])
[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
foreach($line in $r.Lines){
 $x=1280;$y=720;$right=0;$bottom=0
 foreach($word in $line.Words){
  $a=$word.BoundingRect
  $x=[Math]::Min([double]$a.X,[double]$x);$y=[Math]::Min([double]$a.Y,[double]$y)
  $right=[Math]::Max([double]($a.X+$a.Width),[double]$right);$bottom=[Math]::Max([double]($a.Y+$a.Height),[double]$bottom)
 }
 ConvertTo-Json -Compress @($line.Text,$x,$y,$right,$bottom)
}
"""


def detect(source, t, powershell):
    raw = subprocess.check_output(
        perception.media(
            source,
            t,
            1,
            "-frames:v",
            "1",
            "-vf",
            "scale=1280:720",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
        ),
        creationflags=0x08000000,
    )
    if not raw:
        return []
    with tempfile.TemporaryDirectory() as wd:
        file = Path(wd) / "frame.png"
        subprocess.run(
            [
                perception.media(source, t, 1)[0],
                "-loglevel",
                "error",
                "-f",
                "rawvideo",
                "-s",
                "1280x720",
                "-pix_fmt",
                "rgb24",
                "-i",
                "pipe:0",
                file,
            ],
            input=raw,
            check=True,
            creationflags=0x08000000,
        )
        try:
            for line in (
                powershell(OCR, {"CF_FRAME": str(file)})
                .stdout.decode("utf8")
                .splitlines()
            ):
                text, x, y, r, b = json.loads(line)
                if re.search(
                    r"реклам|бонус|промо|скидк|казино|ставки|sponsor|promo|bonus|casino|betting|sale|discount|\bad\b",
                    text,
                    re.I,
                ):
                    left = max(0, int(x / 12.8) - 3)
                    top = max(0, int(y / 7.2) - 3)
                    return [
                        left,
                        top,
                        min(100 - left, max(5, int(r / 12.8) - left + 4)),
                        min(100 - top, max(5, int(b / 7.2) - top + 4)),
                    ]
        except (TypeError, ValueError, subprocess.TimeoutExpired):
            pass
    if not semantic.path("clip"):
        return []
    frame = np.frombuffer(raw, "u1").reshape(720, 1280, 3)
    best = 0.025
    box = []
    with semantic.guard:
        refs = np.stack(
            [
                semantic.vector(s)
                for s in [
                    "a colorful advertising banner with a discount promo code",
                    "a casino betting advertisement",
                    "a movie scene with subtitles",
                    "a video game screenshot",
                    "a person speaking",
                ]
            ]
        )
        for x, y, w, h in [
            (0, 0, 100, 23),
            (0, 77, 100, 23),
            (0, 0, 35, 30),
            (65, 0, 35, 30),
            (0, 70, 35, 30),
            (65, 70, 35, 30),
        ]:
            region = frame[
                np.linspace(y * 7.2, (y + h) * 7.2 - 1, 224, dtype=int)[:, None],
                np.linspace(x * 12.8, (x + w) * 12.8 - 1, 224, dtype=int),
            ]
            sim = refs @ semantic.model("clip").clip(region)
            score = max(sim[:2]) - max(sim[2:])
            if max(sim[:2]) > 0.23 and score > best:
                best = score
                box = [x, y, w, h]
    return box
