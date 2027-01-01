# ClipForge

[Windows release manager guide (Russian)](MANAGER-RU.md) · [Release notes](NOTES.md)

Portable projects can include a sibling .json.media folder. Keep the two together. Verify and repair checks selected local weights against the pinned manifest. External model copies remain untouched. System settings let you choose whether to receive beta builds.

A Windows editor for turning recordings, movies and live streams into short clips. Review the same project in Studio, Review and Text, then export MP4s for vertical, horizontal or square playback.

## 1.1 workflows

- **Games** under Find and split or channel monitoring checks visual motion four times a second, even without AST or audio. A local comparison suppresses constant motion and single cuts. A simultaneous rise in audio increases the score. Scores rank candidates and do not confirm a kill, victory or specific game event. Enable detailed AST separately for archived audio. It can take substantial time on long files.
- Select an archive resolution cap from 160p to 1080p. A lower cap reduces disk and network use and limits the quality of clips from that copy. Partial downloads stay alongside the target for yt-dlp to resume when possible. Keep the same cap when retrying. Failed segments interrupt the job rather than silently dropping content.

- Open **Video**, **Film** or **Live** for separate last-used search or recording settings. Use **Project → Open source moment** after importing a supported link. YouTube, Twitch and VK links include a time parameter. Other sites or clients may open at the beginning.
- **Live → Channel monitoring → Twitch / Kick · after stream** checks up to 30 public archives. Use a channel URL. Select whether to include the latest full recording at enrollment. The watcher waits while the channel is live, then allows at least two minutes for the archive. Keep the editor open. A full replay can recover a missing beginning. It is processed as a separate video. A public archive is required. Recorded chat on these two sites requires manual timestamps.
- **YouTube** can optionally read chat replay through yt-dlp. The temporary replay is discarded and only capped message times enter analysis. Unavailable chat does not stop clipping. Channel downloads and analysis are serial. A paused analysis takes precedence over new downloads.
- In **Find and split**, choose a primary film category and add any of the other five. Each model encodes the source once per search. Categories take turns and overlapping results are skipped. Compare the first and optionally last four minutes in Select episodes. Ranking favors complete dialogue and penalizes clipped and repetitive phrases. Review the results before export.
- **Library → Continue analysis** resumes the last saved block. Automatic speech and long peak search save progress every five minutes of source time. Peak search includes overlapping context and reranks the combined candidates. Other modes resume at file boundaries after speech. Save a draft copy to keep a paused plan separately.
- **Export → Cuts and inserts** removes multiple ranges and moves insert markers relative to the beginning of a clip. Review calculated duration, then apply. Timed words use their midpoints to decide which survive cuts. Captions without timings use estimates. Word edits apply to all clips sharing that transcript. A new word inside an existing one shares its time. SRT uses the edited timeline and includes pause inserts. The main player skips manual cuts approximately. Check the rendered result for frame timing.
- **Effects** can track detected camera position at up to 80 samples and refresh automatic banner masks up to 16 times. Fast motion and missed detections can expose a banner. Placement warnings estimate overlap and do not guarantee compliance with social platform overlays.
- **Export → Batch actions** replaces queued jobs for selected ranges with their latest settings. Keep favorites removes unstarred cuts from the project with undo. Source files and queued tasks remain intact.
- **System → Encoder** runs a real H.264 probe. Automatic selection tries NVIDIA NVENC, Intel Quick Sync, AMD AMF and CPU in order. Failed hardware exports retry with x264. Live capture can retry on CPU before its first usable segment. This affects encoding, not every effect or model. Short projects may be faster on CPU. Interrupted model files resume when the server supports ranges, then pass size and SHA-256 checks.
- **Publishing** shows setup tips and per-platform queue status. An unconfirmed upload requires review. The last 500 acknowledged destinations and time ranges are checked locally using the source URL or name and duration. This is a convenience check, not a server-side guarantee. Clearing transfer history clears this list. Tokens stay in memory.
- **System** can check for an update and restart a packaged build. Save work before restarting. The local issues log stores the last 100 editor event times, versions and areas.

## 1.0 stable

- Use Live stream → Check without recording to test a channel before starting. An online result means that the source resolved. It does not guarantee uninterrupted recording.
- Simple HLS media playlists can resume after a failed playlist reload. Up to four attempts are made. Keep capture.log with the original segments when reporting interruptions. Missing segments cannot be recovered if they have left the live window. Master playlists and expiring links may need a manual restart.
- If the service does not confirm delivery, check the selected output directory for a Transfer- folder containing clip.mp4 and caption.txt. Verify the destination before retrying.
- Cloud error messages distinguish rejected credentials, missing models, payment requirements and rate limits.

## 0.8 features

- Open Length and ranking to skip repeated dialogue. Smart search compares quiet and loud sections locally. Matching keywords bypass repeat filtering. Scores are heuristic, not probabilities.
- In My presets, open Template editor to position captions, pick a color and adjust the split. Choose Update styles to fetch the optional data-only styles.json from this repository's main branch. Custom presets stay separate.
- Enable speech cleanup in My presets and apply it before export. Use word timings for best results. The source timeline stays unchanged. Gaps without dialogue may contain music or action. Preview before sharing. Cleanup supports up to 60 cuts per clip.
- System settings can check available memory, disk space, selected models and audio tracks. Apply recommendations to set the current output size and speech memory mode.
- The Providers tab includes [OpenRouter Free](https://openrouter.ai/openrouter/free) and [Gemini](https://ai.google.dev/gemini-api/docs/openai) text profiles. Supply your own key. Enter an available model ID for Gemini and verify provider pricing before use.
- Individual models can be verified and repaired without replacing the editor. Model versions are pinned to this build.

**1.0 stable · Windows 10/11 x64 · English and Russian**

## Get started

1. Download the versioned editor EXE from [GitHub Releases](https://github.com/adoddys1/ClipForge/releases) (for 1.1.0, choose ClipForge-1.1.0.exe). This is an unsigned portable program. It contains the Python runtime, FFmpeg and editor. You need [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/).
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

- **Highlights** combines peaks, punctuation, common reactions, AST sound labels and chat density. Signals within two seconds reinforce each other. Set a weight to zero to skip it. The displayed score from 1 to 10 is a heuristic. It estimates the strength of the opening, how complete the spoken passage is and the contrast in the audio. It does not predict views.
- Set a target length and an adaptive range to favor pauses or sentence endings. The target caps the minimum. A short source can still yield a shorter clip. **Split near pauses** adjusts part boundaries without leaving gaps.
- Enter phrases separated by commas and enable **Prioritize phrases** to boost matches among other highlights. Clear this option for phrase-only results. Simple Russian and English suffix matching is approximate. **Audition phrases** lets you listen and make a clip from a match.
- **Library** offers +3, +5 and +10 more cuts and a file history reset. A local fingerprint links previous timestamps to the same media across projects. More results require enough unused material. Review the selected mode and query before using this shortcut.

- **CLIP** compares your description with video frames sampled every 10, 4 or 1 seconds. Try “a car chase at high speed”. English prompts work best. A short dictionary maps some common Russian prompts. Similar frames are suppressed. CLIP runs locally on CPU and can be slow on long recordings.
- **E5** compares the meaning of your query with groups of adjacent captions. Import SRT or select **Run Whisper first** for an uncaptioned selection. A request such as “car broke down” can match “the engine stalled”. Neither search mode guarantees a relevant match.
- **Film · by category** uses E5 with captions and/or CLIP with sampled frames to rank dialogue, humor, conflict, intrigue, emotion and action. This is a relative ranking. A top result can still be unrelated. Use **Select episodes** to review matching ranges and choose which files to process.
- **Film** looks for abrupt cuts. Open an episode folder and select **All sources** to skip common animated openings. This compares the first four minutes of each pair of episodes for five or more consecutive matching seconds. Processing time grows with the number of episodes. **Studio+ → System** can select audio by language tag on import and generate a temporary MP4.
- **By duration** can process the entire file. **Rank parts** uses audio contrast, selected AST events, chat timestamps and expressive cues. The optional gambling filter checks text and, if installed, CLIP samples of candidate clips. Review matches manually.

- **Chat timestamps** accepts one time per line in TXT or CSV, using HH:MM:SS. Apply the offset before scoring. Imported timestamps apply to the current session. A negative offset can compensate for reaction delay.

## Live beta

Use **Live** with a public Twitch, Kick, YouTube, VK or TikTok stream, or a direct HTTPS HLS playlist ending in .m3u8. Stream resolution uses yt-dlp. Support depends on the platform and accessible combined audio/video streams. Login-only sources and DRM are unsupported.

Set segment length (15–300 seconds) and total recording limit (1–720 minutes). **Scan each completed segment** is opt-in. The app records to disk and adds playable parts to the project as each finishes. Multiple sessions can run together. Encoding and model inference compete for CPU. A highlight spanning two parts can be split. Stop recordings from **Live** and wait for the final part before quitting. The default capture directory is Videos/ClipForge. Files persist after exit.

**Live → Channel monitoring** saves a public channel URL without query parameters. For YouTube, use a channel live URL ending in /live. Enable each channel explicitly. ClipForge polls while open, including subsequent launches. When a channel is online the app starts a bounded recording and can start another if it stays online. Disable the channel to stop future checks. Stopping a session manually also disables its monitor.

When scanning, choose per-segment analysis or **Analyze when recording ends**. **Rank entire session** keeps an additional combined MP4. Allow room for both the segments and this file. The final pass can select clips that span segment boundaries. It ranks up to 250 candidates, then applies the clip count and rolling hourly limit. Interim highlights stay provisional until the final pass. Favorites, edited cuts and the current selection are kept. Separate recording sessions are ranked independently. The final pass uses the local recording, without fetching a missing beginning from a platform archive.

**YouTube · new uploads** monitors a public channel's videos and streams tabs while ClipForge runs. Paste the channel URL and choose a preset to snapshot for that channel. Items visible when you enroll are skipped. The watcher checks up to 40 items per tab, skips identified Shorts and active streams and drains the backlog one item at a time. A busy channel, private videos or an extraction failure can cause missed items. Downloads stay in the Channels subfolder. Review local storage regularly. Use a separate live URL to monitor the same channel for live capture.

Optional [Twitch IRC](https://dev.twitch.tv/docs/irc/authenticate-bot/) requires your Twitch login, channel name and a user access token with chat:read. The channel name can be inferred from a Twitch channel URL. The optional oauth prefix is removed automatically. Only message arrival times are used for scoring. Chat from other services can be supplied as a timestamp file.

## Framing and captions

- Export 9:16, 16:9 or 1:1, at 720 or 1080 reference resolution. Select **Studio+ → Loops → Export 60 fps** for 60 fps output. Slower source footage can contain repeated frames.
- **Effects and framing** includes grain, hue, tilt, borders, sharpening, vignette, particles, progress, black bar detection and blurred padding. Optionally vary zoom, hue and angle across cuts. **Smart cinema** samples faces, follows a likely speaker, and switches to a wide composition for distant faces or missing detections. Face size and approximate mouth movement are used. Short shots may be missed.
- **Detect camera per cut** estimates one camera rectangle for each export and falls back to the manual crop. Moving the webcam mid-cut can defeat this estimate. Configure width, height, position and side padding. The camera comes from the recording.
- **Loops** includes nine original 60 fps animations with hover previews, plus legacy choices and custom local media. Fit preserves the entire frame. Shuffle, end on a full cycle, adjust pulse volume or enable a bouncing logo. Drop and Vault finish with a burst. Impact sounds follow their half-second contacts including the end-alignment offset.
- **Words and titles** supports custom fonts, karaoke with Whisper word timestamps, active-word emphasis, a separate part number and upper and lower titles. Plain captions without word timing use estimated intervals. Drag items in **Position on frame** and use the wheel to resize. Placeholders for empty layers are only guides.
- **Overlays** supports a shared image, GIF or video at multiple comma-separated times. Set size, speed, volume, disclosure and backdrop. Use a freeze to pause the clip and resume afterward. Phrase alignment uses nearby enabled subtitle endings. Otherwise inserts follow the specified times.
- Store up to eight additional blur rectangles, including in channel presets. By default automatic banner checks sample three frames with Windows OCR and optional CLIP. Enable refreshed masks for short time windows. Review for missed or incorrectly blurred material.
- Pin styling to one cut, assign a source preset or select several cuts in Library. The editor approximates the result. Check camera tracking, titles, masks and effects with the eight-second test render before a full batch.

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

**Studio+ → Publishing** prepares the selected cut, favorites or a batch, with a delay between sends. Review the destination and confirm before starting. Queue metadata and history are saved locally. Tokens expire from memory on exit. Restored tasks stay paused until you provide credentials and explicitly resume them. Select **Manage transfers** to edit the title or delivery hours, move a task to the front, resume or remove it. Matching hours mean all day. A YouTube publication time is separate from the local upload window. Clearing pending items does not cancel a transfer already in progress.

- [Telegram](https://core.telegram.org/bots/api#sendvideo) requires a bot token and a chat ID or channel handle. Check account verifies bot identity. Use your own bot with polling enabled to pair a private chat using Start, or enter a chat ID. Send a test only to a destination you control. Choose video or document, up to 50 MB. Optionally authorize automatic sends for new live highlights, new regular cuts or newly starred clips until stopped. Connection checks can retry before upload. Verify delivery before retrying an interrupted upload.
- [YouTube](https://developers.google.com/identity/protocols/oauth2/native-app) supports authorized upload tokens or your own Google desktop OAuth client. Enable the YouTube Data API for that client. Choose private, unlisted or public, description and comma-separated tags. A future publication time requests public release. Optional automatic uploads of new cuts are private only and apply while the session is active. Check processing in YouTube Studio.
- [TikTok desktop sign-in](https://developers.tiktok.com/doc/login-kit-desktop) requires your registered client with the loopback redirect http://127.0.0.1:54972/callback. You can also paste an access token. Inbox upload uses video.upload. [Direct post](https://developers.tiktok.com/doc/content-posting-api-reference-direct-post) requires video.publish, a creator check, a privacy selection and confirmation for one cut. Interaction and disclosure options depend on account permissions.

No developer credentials are bundled. Sign in again when tokens expire. Remote services are experimental. Local tests use synthetic capture and mocked upload responses. Real accounts, public stream availability and provider approvals are outside this test coverage.

## Recovery and maintenance

Project JSON references local files. Moving them breaks those references. Use **Library → Save a copy** for a named draft. Pause multi-file analysis between files and resume in Library. Interrupted peak analysis and speech on long files resume from the last saved five-minute block. Library lists up to 150 recent exports. Use **Studio+ → Save draft** for temporary or converted files. The last draft includes captions, styles and the export queue. Starting a batch or finishing a queued item refreshes that draft. Recovery copies can consume as much space as the original media. **Recover project** restores it for review before restarting export. Close other instances before saving a draft.

**System** shows free space and can clean unused draft copies, write a diagnostics file, prevent sleep during export, show a Windows notification or launch the EXE at sign-in. End-of-queue actions require confirmation. Optional automatic update checks download a newer GitHub release to %LOCALAPPDATA%/ClipForge/updates and verify its published SHA-256 digest. On restart with updates enabled, ClipForge checks the digest with GitHub again and starts the newer per-user installer. This requires an internet connection. System settings can also clean unused cache copies before analysis. The storage migration tool copies the EXE and ClipForge-owned model files to a new folder, verifies the copied model files and uses the new model path on restart. Original files stay intact. Shared external models are left in place. Start the new EXE from the destination to run the relocated copy.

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
.\.venv\Scripts\python.exe -m unittest discover -v
~~~

The original MP4 loops are tracked under motion/. Optional regeneration with motion.py requires Pillow and FFmpeg. The UI uses HTML, CSS and JavaScript with no frontend build chain. The desktop entry point is clipforge.py. The optional build creates dist/ClipForge-<version>.exe. Tests generate short synthetic clips, verify that completed segments arrive before capture ends, inspect exported pixels and mock external transfers.

## License and credits

Original ClipForge code and artwork are released under MIT. Third-party components retain their own licenses. The frontend embeds Inter, Geist Mono and Lucide. License notices are included in editor.css. Model weights are not bundled. FFmpeg runs as a separate executable. See [FFmpeg](https://ffmpeg.org/), [Gyan Windows builds](https://www.gyan.dev/ffmpeg/builds/), [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg) and [FFmpeg source](https://git.ffmpeg.org/ffmpeg.git). Dependencies are listed in requirements.txt.
