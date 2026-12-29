# ClipForge

A Windows editor for turning recordings, movies and live streams into short clips. Review the same project in Studio, Review and Text, then export MP4s for vertical, horizontal or square playback.

**0.5 beta · Windows 10/11 x64 · English and Russian**

## Get started

1. Download [ClipForge-0.5.exe](https://github.com/adoddys1/ClipForge/releases/download/v0.5.0-beta/ClipForge-0.5.exe). This is an unsigned portable program. It contains the Python runtime, FFmpeg and editor. You need [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/).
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

- **Highlights** combines peaks, punctuation, AST sound labels and chat density. Signals within two seconds reinforce each other. Set a weight to zero to skip it. Fast skips sound classification. Detailed analysis costs more time. Enter a phrase for exact caption search or leave the field blank for automatic highlights.
- **CLIP** compares your description with video frames sampled every 10, 4 or 1 seconds. Try “a car chase at high speed”. English prompts work best. A short dictionary maps some common Russian prompts. Similar frames are suppressed. CLIP runs locally on CPU and can be slow on long recordings.
- **E5** compares the meaning of your query with groups of adjacent captions. Import SRT or select **Run Whisper first** for an uncaptioned selection. A request such as “car broke down” can match “the engine stalled”. Neither search mode guarantees a relevant match.
- **Film** looks for abrupt cuts. Open an episode folder and select **All sources** to skip common animated openings. This compares the first four minutes of each pair of episodes for five or more consecutive matching seconds. Processing time grows with the number of episodes. **Studio+ → System** can select audio by language tag on import and generate a temporary MP4.
- **By duration** can process the entire file. **Rank parts** favors dynamic audio and expressive cues. The optional gambling filter checks text and, if installed, CLIP samples of candidate clips. Review matches manually.

- **Chat timestamps** accepts one time per line in TXT or CSV, using HH:MM:SS. Apply the offset before scoring. Imported timestamps apply to the current session. A negative offset can compensate for reaction delay.

## Live beta

Use **Live** with a public Twitch, Kick, YouTube, VK or TikTok stream, or a direct HTTPS HLS playlist ending in .m3u8. Stream resolution uses yt-dlp. Support depends on the platform and accessible combined audio/video streams. Login-only sources and DRM are unsupported.

Set segment length (15–300 seconds) and total recording limit (1–720 minutes). **Scan each completed segment** is opt-in. The app records to disk and adds playable parts to the project as each finishes. Multiple sessions can run together. Encoding and model inference compete for CPU. A highlight spanning two parts can be split. Stop recordings from **Live** and wait for the final part before quitting. The default capture directory is Videos/ClipForge. Files persist after exit.

**Live → Channel monitoring** saves a public channel URL without query parameters. For YouTube, use a channel live URL ending in /live. Enable each channel explicitly. ClipForge polls while open, including subsequent launches. When a channel is online the app starts a bounded recording and can start another if it stays online. Disable the channel to stop future checks. Stopping a session manually also disables its monitor.

Choose analysis per completed segment or after recording stops. The rolling hourly limit is per recording session. Optional speech recognition is local. Monitor settings persist, but chat credentials do not. For a one-off recording enable **Scan each completed segment** to use the analysis options.

Optional [Twitch IRC](https://dev.twitch.tv/docs/irc/authenticate-bot/) requires your Twitch login, channel name and a user access token with chat:read. The channel name can be inferred from a Twitch channel URL. The optional oauth prefix is removed automatically. Only message arrival times are used for scoring. Chat from other services can be supplied as a timestamp file.

## Framing and captions

- Output sizes include 9:16, 16:9 and 1:1, at 720 or 1080 reference resolution and 30 fps. Zoom and horizontal/vertical position apply to fill mode.
- **Studio+ → Effects and framing** includes grain, hue, tilt, borders, sharpening, vignette, particles, progress, black bar detection and blurred padding in Fit mode. Face following in Fill mode samples up to four minutes and estimates the speaker using face size and mouth motion. It can switch incorrectly.
- **Find camera** estimates a camera box from up to 90 seconds of footage. You can draw the source rectangle yourself. Adjust output size and position in the frame inspector. This duplicates an existing camera region in the recording.
- Use rings, plasma, tunnel or a local background. Fit preserves the entire frame. Stretch fills the area. Fill crops the edges. Swap top and bottom, shift the palette, add a logo, caption or synthetic pulse sound. Original loop audio is muted.
- **Words and titles** includes local TTF/OTF fonts, one-word captions and karaoke. Word timing is estimated by dividing each cue equally. Split cues into words to edit their timing in Text. Titles can use a phrase from the cut and the placeholders {n} and {total}.
- **Overlays** accepts images, GIFs or video with optional sound, start, duration and disclosure. Windows OCR looks for common promotion words in the paused frame. CLIP can suggest a region if OCR fails. Blur is a single fixed rectangle. Check placement after reframing.
- Pin styling to one cut or associate a preset with a source filename. The live canvas approximates the result. Use **Test · 8 seconds** for the actual FFmpeg effects before starting a full batch.

- The filmstrip samples up to the first 90 seconds of a source. The waveform is shown for ranges up to six minutes. Long operations show estimated progress between processing steps.

## Local models

The optional downloads go under %LOCALAPPDATA%/ClipForge/models. ClipForge can reuse compatible Whisper, AST, YuNet, E5 and CLIP model files from a local Klipper installation read-only. Third-party application files are not included in the release.

| Feature | Model | Local folder or file |
| --- | --- | --- |
| Speech | [faster-whisper large-v3-turbo](https://huggingface.co/dropbox-dash/faster-whisper-large-v3-turbo) | whisper-large-v3-turbo/ |
| Sound categories | [AST AudioSet](https://huggingface.co/MIT/ast-finetuned-audioset-10-10-0.4593) | ast/ |
| Faces | [YuNet](https://huggingface.co/opencv/face_detection_yunet) | face_detection_yunet_2023mar.onnx |
| Lower-memory speech | [Whisper Small](https://huggingface.co/Systran/faster-whisper-small) | whisper-small/ |
| Dialogue | [Multilingual E5 Small](https://huggingface.co/intfloat/multilingual-e5-small) | e5/ |
| Visual search | [CLIP ViT-B/32](https://huggingface.co/sentence-transformers/clip-ViT-B-32) | clip/ (from 0_CLIPModel) |

Allow several GB of space. The built-in downloader uses pinned model revisions. Whisper can use NVIDIA CUDA with compatible cuBLAS libraries and falls back to CPU INT8. The optional local PyTorch runtime fallback accepts only three known DLLs after checksum verification. Low-memory mode frees models between tasks. Select Whisper Small to use the lighter download. AST labels include laughter, shouts, shots and impacts. Gaming candidates need action sounds and movement. Model scores are estimates and can be wrong.

## Providers and sharing

Settings → Providers supports OpenAI-compatible chat and speech endpoints, and Anthropic Messages for text. Use an HTTPS base URL without credentials or a query string. A bare origin adds /v1. Enter the gateway's actual model IDs. The editor asks before sending the selected transcript or audio. A text request is limited to 35,000 characters, and speech is processed in chunks up to seven minutes.

Provider keys remain in session memory. Profile names, base URLs, model IDs and preferences are stored locally in workspace.json. Never paste secrets into project names, URLs, subtitles or model fields.

**Studio+ → Publishing** prepares the selected cut, favorites or a batch, with a delay between sends. Review the destination and confirm before starting. The queue, transfer history and tokens last until exit. Clearing pending items does not cancel a transfer already in progress.

- [Telegram](https://core.telegram.org/bots/api#sendvideo) requires a bot token and a chat ID or channel handle. Check account verifies bot identity, not chat permissions. Choose video or document, up to 50 MB. Optionally authorize automatic sends for new live highlights or newly starred clips until stopped. Connection checks can retry before upload. Verify delivery before retrying an interrupted upload.
- [YouTube](https://developers.google.com/identity/protocols/oauth2/native-app) supports authorized upload tokens or your own Google desktop OAuth client. Enable the YouTube Data API for that client. Choose private, unlisted or public, description and comma-separated tags. A future publication time requests public release. Check processing in YouTube Studio.
- [TikTok desktop sign-in](https://developers.tiktok.com/doc/login-kit-desktop) requires your registered client with the loopback redirect http://127.0.0.1:54972/callback. You can also paste an access token. Inbox upload uses video.upload. [Direct post](https://developers.tiktok.com/doc/content-posting-api-reference-direct-post) requires video.publish, a creator check, a privacy selection and confirmation for one cut. Interaction and disclosure options depend on account permissions.

No developer credentials are bundled. Sign in again when tokens expire. Remote services are experimental. Local tests use synthetic capture and mocked upload responses. Real accounts, public stream availability and provider approvals are outside this test coverage.

## Recovery and maintenance

Project JSON references local files. Moving them breaks those references. Use **Studio+ → Save draft** for temporary or converted files. The last draft includes captions, styles and the export queue. Starting a batch or finishing a queued item refreshes that draft. Recovery copies can consume as much space as the original media. **Recover project** restores it for review before restarting export. Close other instances before saving a draft.

**System** shows free space and can clean unused draft copies, write a diagnostics file, prevent sleep during export, show a Windows notification or launch the EXE at sign-in. End-of-queue actions require confirmation. Optional automatic update checks download a newer GitHub release to %LOCALAPPDATA%/ClipForge/updates and verify its published SHA-256 digest. Launch the new file manually.

Project files, drafts, saved channel URLs and preferences contain local data. Keep them private. Only open projects and media from trusted sources.

## Run from source

Install Python 3.12 x64 and WebView2. In a writable copy of the repository, run PowerShell.

~~~powershell
.\Setup.ps1
.\Run.cmd

# Optional downloads
.\Setup.ps1 -ModelsOnly -Speech -Sounds -Faces

# Rebuild the portable executable
.\Setup.ps1 -Build
.\.venv\Scripts\python.exe -m unittest -v test_app test_media test_v5
~~~

The UI uses HTML, CSS and JavaScript with no frontend build chain. The desktop entry point is clipforge.py. The optional build creates dist/ClipForge-0.5.exe. Tests generate short synthetic clips, verify that completed segments arrive before capture ends, inspect exported pixels and mock external transfers.

## License and credits

Original ClipForge code and artwork are released under MIT. Third-party components retain their own licenses. The frontend embeds Inter, Geist Mono and Lucide. License notices are included in editor.css. Model weights are not bundled. FFmpeg runs as a separate executable. See [FFmpeg](https://ffmpeg.org/), [Gyan Windows builds](https://www.gyan.dev/ffmpeg/builds/), [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg) and [FFmpeg source](https://git.ffmpeg.org/ffmpeg.git). Dependencies are listed in requirements.txt.
