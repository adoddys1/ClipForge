$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$avlibs = python -c "import av,pathlib;print(pathlib.Path(av.__file__).resolve().parent.parent/'av.libs')"
python -m PyInstaller --noconfirm --onefile --windowed --name ClipForge-0.6 --icon app.ico --add-data "editor.html:." --add-data "editor.css:." --add-data "editor.js:." --add-data "automation.js:." --add-data "extensions.js:." --add-data "studio6.js:." --add-data "rings.mp4:." --add-data "motion:motion" --add-binary "ffmpeg.exe:." --hidden-import webview.platforms.edgechromium --hidden-import webview.platforms.winforms --hidden-import clr --hidden-import pythonnet --collect-all pythonnet --collect-all clr_loader --exclude-module tkinter --exclude-module PyQt6 --collect-all ctranslate2 --collect-data faster_whisper --collect-all av --add-binary "$avlibs/*.dll:av.libs" --collect-binaries onnxruntime --copy-metadata faster-whisper --collect-submodules onnxruntime.capi  --exclude-module torch --exclude-module tensorflow --exclude-module transformers --exclude-module matplotlib --exclude-module PySide6 --exclude-module gi --exclude-module qtpy clipforge.py *> buildlog.txt
Get-Content buildlog.txt -Tail 15
if ($LASTEXITCODE -ne 0) {throw "Build failed. See buildlog.txt."}

