# ClipForge

ClipForge is a Windows video editor for finding short highlights in long recordings. Search for reactions and action, review the suggested cuts, add captions and export individual MP4 files. Local processing works without an account, API key or daily clip quota.

**Beta 0.3 · Windows 10/11 x64 · English and Russian**

## Quick start

1. Install [Python 3.12 x64](https://www.python.org/downloads/windows/) and [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/) if missing. Check that `python --version` prints Python 3.12.
2. Download the source ZIP from **Code → Download ZIP** and extract it to a writable folder.
3. Open PowerShell in that folder. Review the setup script, then run one of these commands.

~~~powershell
# Basic editor with local file import, SRT, volume analysis and export
.\Setup.ps1

# Or add all optional model weights
.\Setup.ps1 -AllModels

# Or install only the models you want
.\Setup.ps1 -Speech -Faces
~~~

4. Double-click **Run.cmd**. To select English, open **Настроить → Язык → English**, click **Готово** and restart. English and Russian UI settings are independent of the transcription language.
5. Choose **Open video**. For reliable playback, start with an H.264 MP4 with AAC audio. Public link import is experimental and depends on site availability and yt-dlp. Live streams, login-only material and DRM are outside this beta.
6. Click **Find highlights**, choose a target length and clip count, and run **Find offline**. Click a timestamp to preview. Select the clips you want and save them in a new folder. Use **Export** for the current selection.

Use footage you own or have permission to edit. Project edits are held in memory. Export subtitles and video before closing.

## Optional models

The setup script installs dependencies in a local virtual environment. Flags control model downloads independently. You can add models later with **.\Setup.ps1 -ModelsOnly -Speech -Sounds -Faces**. No weights are committed to this repository. By default the editor reads files in **%LOCALAPPDATA%\ClipForge\models**. Compatible pre-existing Whisper, AST and YuNet files in the local Klipper installation can also be detected read-only. The app does not import code from that installation.

| Flag | Source and local location | Behavior |
| --- | --- | --- |
| -Speech | [faster-whisper large-v3-turbo](https://huggingface.co/dropbox-dash/faster-whisper-large-v3-turbo) in whisper-large-v3-turbo/ | Local word timestamps on CPU with INT8. A different compatible model folder can be selected in Subtitles. |
| -Sounds | [AST AudioSet](https://huggingface.co/MIT/ast-finetuned-audioset-10-10-0.4593) in ast/ | Detects laughter, shouting and combat sounds. Gaming candidates also need movement in the video. |
| -Faces | [YuNet](https://huggingface.co/opencv/face_detection_yunet) in face_detection_yunet_2023mar.onnx | Samples up to 18 frames and centers a single crop on the median position of the dominant face. |

Download sizes depend on model precision. Allow several GB of free disk space. Read the upstream model terms before downloading or redistributing. The setup script downloads public files from Hugging Face over HTTPS. Models run locally. Disable sound categories under **Find highlights** or turn off **Center on a face**. Select **Free memory** to release the cached Whisper model.

## Editing

- **Auto mode** is the default. Enable **Settings → Manual trim** to drag the clip boundaries or type exact times.
- **Sound and captions** ranks volume changes, loud audio, questions, exclamations and enabled AST classes. The score shown for an AST label is a model output, not a prediction of audience engagement. For long videos, quick analysis samples high-energy regions and other windows. **Scan entire recording** takes longer. Audio classification may miss events or flag TV and music. Gaming action is a heuristic for combat sounds and motion. It cannot verify kills, wins or game state.
- **Subtitles** can use a local model, imported UTF-8 SRT or a compatible speech provider. Transcribe before searching by phrase. Adjust grouping before editing individual cues. Import uses source times. SRT export starts at the selected cut. MP4 export burns in enabled captions.
- **Framing** uses Fill for face centering. The crop is static within each clip. If no face is found, the existing framing stays in place. Move the horizontal or vertical sliders to switch to manual framing.
- **Background** supports a built-in silent ring loop and a user video. Export supports 9:16, 16:9 and square at 720p or 1080p, 30 fps.
- **Workspace** includes Graphite, Daylight, AMOLED, Deep Ocean, Pine and Plum. Click the lock, drag sections between the two sidebars, adjust width and timeline height at panel edges, or resize a block at its bottom corner. Lock the layout again to prevent changes. Drag the title strip to move the window.

## Provider profiles

Use **Providers → +**. Enter a name, protocol, HTTPS base URL and model identifier. Enter API keys only in the password field. The editor keeps keys in memory for the session. Non-secret profile metadata and layout preferences are stored locally in **%LOCALAPPDATA%\ClipForge\workspace.json**. Never put secrets in names, URLs or model identifiers.

| Protocol | Text search | Cloud speech |
| --- | --- | --- |
| OpenAI compatible | POST /chat/completions | POST /audio/transcriptions with verbose_json and word or segment timestamps |
| Anthropic Messages | POST /messages with x-api-key | Use local Whisper or a separate compatible speech provider |

A bare origin adds /v1. A URL with a path uses that path unchanged. For example, a custom gateway can use **https://example.org/v1**. Use the actual model IDs supplied by your provider. Choose the active profile before using **AI search**. Text search sends the prompt and selected transcript. Cloud transcription sends selected audio in chunks of up to seven minutes. The app requests confirmation before these operations. Providers may charge for use. Local processing requires no paid APIs.

## Build and test

~~~powershell
.\Setup.ps1 -Build
.\.venv\Scripts\python.exe -m unittest -v test_app
~~~

The optional build step creates **dist\ClipForge-0.3.exe**. It packages the runtime and FFmpeg but leaves model weights outside the executable. The source runs without PyInstaller. For local development, the entry point is **clipforge.py**. Use the same virtual environment when invoking **build.ps1** separately.

The included tests cover provider payloads with mocked responses, credential exclusion from settings, selection logic, phrase matching and motion gating. Real-world detection quality depends on your recording. Report problems with reproduction steps and your Windows version. Do not include access keys, recordings or private paths in public issues.

## License

Original ClipForge code and artwork are released under the MIT license. Third-party dependencies and models retain their own terms. In particular, check the [FFmpeg licensing guidance](https://ffmpeg.org/legal.html) and the license of the actual codec build before redistributing a bundled executable. This repository distributes source and original assets only.
