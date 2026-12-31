$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
& .\.venv\Scripts\python.exe manager.py --package
if ($LASTEXITCODE -ne 0) {throw 'Build failed. See manager.log.'}
