# ClipForge

A Windows editor for turning recordings, movies and live streams into short clips. Review the same project in Studio, Review and Text, then export MP4s for vertical, horizontal or square playback.

**0.4 beta · Windows 10/11 x64 · English and Russian**

## Get started

1. Download [ClipForge-0.4.exe](https://github.com/adoddys1/ClipForge/releases/download/v0.4.0-beta/ClipForge-0.4.exe). This is an unsigned portable program. It contains the Python runtime, FFmpeg and editor. You need [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/).
2. Run the EXE. The setup panel can install a per-user copy and Start menu shortcut. This step is optional. Choose the interface language, appearance, output folder and editing defaults. Changing languages takes effect after a restart. In Russian, select **Основное → Язык интерфейса → English → Готово**.
3. Under **Models**, choose the local features you need. Click **Download missing models** if you want to install weights. Existing compatible models are detected. You can skip all downloads and use duration splitting, scene changes, imported SRT and volume peaks.
4. Choose **Open → Open file**. An H.264 MP4 with AAC audio works best. For other codecs, use **Project → Audio track / convert**. Converting a movie can take time and disk space.
5. Click **Find highlights**, choose a mode and run the search. Opening a file never starts clipping. For exact trimming, turn on the scissors and drag the two handles. Shift-drag moves the whole selection.
6. Star the clips to keep. **Export** handles the current cut, favorites and the batch queue. The queue writes to a new subfolder. **Project → Save project** saves local source paths, clip boundaries, stars, captions and the current style in a JSON file.

The editor does not require a login or paid API for local work. Remote providers may bill for use. Only work with footage you are allowed to record, edit and share.

## Three views

- **Studio (1)** has a source list, preview, timeline and inspector. Unlock the panels in the footer to drag inspector sections between sidebars, use their arrow buttons, resize blocks at the bottom right and drag panel dividers. Lock the layout when finished. **Project → Reset panels** restores dimensions and placement.
- **Review (2)** presents a larger gallery. Filter by favorites, sources or clips and change the order. The selected cut follows you between views.
- **Text (3)** lets you jump to a cue, edit the words, change timestamps or add a new caption. Import UTF-8 SRT with source timestamps. Exported SRT starts at the beginning of the cut.

Space toggles playback. The arrow keys move the playhead or a focused trim handle. Manual trim is off initially. The appearance follows Windows by default, with light and dark overrides.

## Finding scenes

- **Highlights** combines volume changes, loud audio, punctuation, optional AST categories and chat density. Adjust relative weights, context before an event, spacing and the detection threshold. Set a weight to zero to skip it. Quick mode samples windows in long videos. Full scan is slower. Phrase search requires captions.
- **Film** detects large visual transitions on downscaled frames sampled four times per second. It proposes clips around cuts. This can miss gradual changes. It does not interpret a plot, identify opening credits or match dialogue by meaning.
- **By duration** and **By part count** split the selected range. A search returns at most 30 parts per source. Open an episode folder to process multiple files using **All sources**. The first audio track is used until you explicitly convert with a different track.
- **Chat timestamps** accepts one time per line in TXT or CSV, using HH:MM:SS. Apply the offset before scoring. Imported timestamps apply to the current session. A negative offset can compensate for reaction delay.

## Live beta

Use **Live** with a public Twitch, Kick, YouTube, VK or TikTok stream, or a direct HTTPS HLS playlist ending in .m3u8. Stream resolution uses yt-dlp. Support depends on the platform and accessible combined audio/video streams. Login-only sources and DRM are unsupported.

Set segment length (15–300 seconds) and total recording limit (1–720 minutes). **Scan each completed segment** is opt-in. The app records to disk and adds playable parts to the project as each finishes. Multiple sessions can run together. Encoding and model inference compete for CPU. A highlight spanning two parts can be split. Stop recordings from **Live** and wait for the final part before quitting. The default capture directory is Videos/ClipForge. Files persist after exit.

Optional [Twitch IRC](https://dev.twitch.tv/docs/irc/authenticate-bot/) requires your Twitch login, channel name and a user access token with chat:read. Enter the token without the oauth prefix. Only message arrival times are used for scoring. Chat from other services can be supplied as a timestamp file.

## Framing and captions

- Output sizes include 9:16, 16:9 and 1:1, at 720 or 1080 reference resolution and 30 fps. Zoom and horizontal/vertical position apply to fill mode.
- Face detection samples up to 18 frames and produces a single crop per cut. Camera overlay duplicates a manually selected region of the recorded picture. It does not capture an external webcam.
- Add a built-in silent loop or your own file below the main picture. The default fits the entire loop with padding. Stretch adjusts its proportions to fill the area. Fill crops the edges. Background audio is excluded.
- Choose typeface, size, outline, vertical position and color. The optional profanity mask uses a small word list. The blur tool covers one stationary rectangle. Review the exported file before publishing.
- The filmstrip samples up to the first 90 seconds of a source. The waveform is shown for ranges up to six minutes. Long operations show estimated progress between processing steps.

## Local models

The optional downloads go under %LOCALAPPDATA%/ClipForge/models. Compatible existing Whisper, AST and YuNet files in a local Klipper installation can also be used read-only. No application code is loaded from those folders.

| Feature | Model | Local folder or file |
| --- | --- | --- |
| Speech | [faster-whisper large-v3-turbo](https://huggingface.co/dropbox-dash/faster-whisper-large-v3-turbo) | whisper-large-v3-turbo/ |
| Sound categories | [AST AudioSet](https://huggingface.co/MIT/ast-finetuned-audioset-10-10-0.4593) | ast/ |
| Faces | [YuNet](https://huggingface.co/opencv/face_detection_yunet) | face_detection_yunet_2023mar.onnx |

Allow several GB of space. The built-in downloader uses pinned model revisions. Whisper runs on CPU with INT8. AST labels include laughter, shouts, shots and impacts. Gaming candidates need action sounds and movement. Model scores are estimates and can be wrong.

## Providers and sharing

Settings → Providers supports OpenAI-compatible chat and speech endpoints, and Anthropic Messages for text. Use an HTTPS base URL without credentials or a query string. A bare origin adds /v1. Enter the gateway's actual model IDs. The editor asks before sending the selected transcript or audio. A text request is limited to 35,000 characters, and speech is processed in chunks up to seven minutes.

Provider keys remain in session memory. Profile names, base URLs, model IDs and preferences are stored locally in workspace.json. Never paste secrets into project names, URLs, subtitles or model fields.

**Export → Share** renders a temporary clip and requests confirmation before transfer. Bring your own authorized token. The app does not register developer applications or renew expired tokens.

- [Telegram Bot API](https://core.telegram.org/bots/api#sendvideo) sends a video to the specified chat. Limit in this beta is 50 MB.
- [YouTube](https://developers.google.com/youtube/v3/guides/using_resumable_upload_protocol) uploads privately using an access token with upload permission. An optional future local time requests scheduled publication. Check processing status in YouTube Studio.
- [TikTok](https://developers.tiktok.com/doc/content-posting-api-reference-upload-video) sends a draft with video.upload permission. Finish the post inside TikTok.

Transfers and external live services are experimental. Account and platform restrictions can prevent uploads. Check the destination before retrying an interrupted transfer. No external posts are sent by the automated tests.

## Storage and limitations

A project references local files. Moving them breaks those references. Temporary downloaded and converted sources cannot be saved as project references. Export them first and reopen a permanent local copy. Project files contain local paths and text. Treat them as private. Save edits before closing. Styling is shared across clips. The current queue, streamed chat, login tokens and unsaved edits are session-only. This beta does not include automatic ad detection, semantic movie search, intro matching or per-word animation.

## Run from source

Install Python 3.12 x64 and WebView2. In a writable copy of the repository, run PowerShell.

~~~powershell
.\Setup.ps1
.\Run.cmd

# Optional downloads
.\Setup.ps1 -ModelsOnly -Speech -Sounds -Faces

# Rebuild the portable executable
.\Setup.ps1 -Build
.\.venv\Scripts\python.exe -m unittest -v test_app test_media
~~~

The UI uses HTML, CSS and JavaScript with no frontend build chain. The desktop entry point is clipforge.py. The optional build creates dist/ClipForge-0.4.exe. Tests generate short synthetic clips, verify that completed segments arrive before capture ends, inspect exported pixels and mock external transfers.

## License and credits

Original ClipForge code and artwork are released under MIT. Third-party components retain their own licenses. The frontend embeds Inter, Geist Mono and Lucide. License notices are included in editor.css. Model weights are not bundled. FFmpeg runs as a separate executable. See [FFmpeg](https://ffmpeg.org/), [Gyan Windows builds](https://www.gyan.dev/ffmpeg/builds/), [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg) and [FFmpeg source](https://git.ffmpeg.org/ffmpeg.git). Dependencies are listed in requirements.txt.
