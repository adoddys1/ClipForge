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
if (!$ModelsOnly) {
    if (!(Test-Path .venv\Scripts\python.exe)) {
        & python -m venv .venv
        if ($LASTEXITCODE -ne 0) {throw 'Install Python 3.12 x64 first.'}
    }
    & .\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
    if ($LASTEXITCODE -ne 0) {throw 'Python dependencies could not be installed.'}
    if (!(Test-Path .\ffmpeg.exe)) {
        $ff = & .\.venv\Scripts\python.exe -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())'
        Copy-Item -LiteralPath $ff -Destination .\ffmpeg.exe
    }
}
if ($AllModels -or $Speech -or $Sounds -or $Faces) {
    $wanted = @()
    if ($AllModels) { $wanted = @('small','speech','ast','face','clip','e5') }
    else {
        if ($Speech) {$wanted += 'speech'}
        if ($Sounds) {$wanted += 'ast'}
        if ($Faces) {$wanted += 'face'}
    }
    & .\.venv\Scripts\python.exe -c "import production,sys;production.install(sys.argv[1:],print)" @wanted
    if ($LASTEXITCODE -ne 0) {throw 'Model installation failed. Run Setup.ps1 first.'}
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

