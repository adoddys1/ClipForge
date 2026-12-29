[CmdletBinding()]
param(
    [switch]$Speech,
    [switch]$Sounds,
    [switch]$Faces,
    [switch]$AllModels,
    [switch]$ModelsOnly,
    [switch]$Build
)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$models = Join-Path $env:LOCALAPPDATA 'ClipForge\models'
$legacy = Join-Path $env:LOCALAPPDATA 'Klipper\models'
function Install-ModelFiles([string]$Repo,[string]$Folder,[string[]]$Names,[string]$Existing) {
    $missing = @($Names | Where-Object { !(Test-Path -LiteralPath (Join-Path $Existing $_) -PathType Leaf) })
    if ($missing.Count -eq 0) { Write-Host "Found existing files for $Repo"; return }
    New-Item -ItemType Directory -Force -Path $Folder | Out-Null
    foreach ($name in $Names) {
        $target = Join-Path $Folder $name
        if (Test-Path -LiteralPath $target) { continue }
        Write-Host "Downloading $Repo / $name"
        $part = "$target.download"
        & curl.exe -fL --retry 3 --proto '=https' --proto-redir '=https' "https://huggingface.co/$Repo/resolve/main/$name" -o $part
        if ($LASTEXITCODE -ne 0) { throw "Download failed for $name" }
        if ($name.EndsWith('.json')) {
            Get-Content -Raw -Encoding UTF8 $part | ConvertFrom-Json | Out-Null
        } elseif ((Get-Item $part).Length -lt 200000) {throw "Unexpected file size for $name"}
        Move-Item -LiteralPath $part -Destination $target
    }
}
if (!$ModelsOnly) {
    if (!(Test-Path .venv\Scripts\python.exe)) {
        & python -m venv .venv
        if ($LASTEXITCODE -ne 0) {throw 'Install Python 3.12 x64 first.'}
    }
    & .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) {throw 'Python dependencies could not be installed.'}
    if (!(Test-Path .\ffmpeg.exe)) {
        $ff = & .\.venv\Scripts\python.exe -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())'
        Copy-Item -LiteralPath $ff -Destination .\ffmpeg.exe
    }
}
if ($Speech -or $AllModels) {
    Install-ModelFiles 'dropbox-dash/faster-whisper-large-v3-turbo' "$models\whisper-large-v3-turbo" @('config.json','preprocessor_config.json','tokenizer.json','vocabulary.json','model.bin') "$legacy\whisper-large-v3-turbo"
}
if ($Sounds -or $AllModels) {
    Install-ModelFiles 'MIT/ast-finetuned-audioset-10-10-0.4593' "$models\ast" @('config.json','preprocessor_config.json','model.safetensors') "$legacy\ast"
}
if ($Faces -or $AllModels) {
    $other = Join-Path $env:USERPROFILE 'Downloads\Клиппер\app\models'
    Install-ModelFiles 'opencv/face_detection_yunet' $models @('face_detection_yunet_2023mar.onnx') $other
}
if ($Build) {
    & .\.venv\Scripts\python.exe -m pip install 'pyinstaller>=6.15,<7'
    if ($LASTEXITCODE -ne 0) {throw 'PyInstaller failed to install.'}
    $before = $env:PATH
    try {
        $env:PATH = (Resolve-Path .\.venv\Scripts).Path + ';' + $before
        & .\build.ps1
    } finally { $env:PATH = $before }
}
Write-Host 'Done. Start ClipForge using Run.cmd or your existing executable.'

