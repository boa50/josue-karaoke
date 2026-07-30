# Josué Karaoke

Josué turns a song or video into a karaoke-style video. It separates the vocal
track from the instrumental, transcribes the vocals into timed subtitles, and
renders those subtitles over a simple video with the instrumental audio.

The project is intended for a Linux machine with an NVIDIA GPU. It uses
separate Python environments for source separation and transcription because
their GPU dependencies differ.

## Pipeline

```text
input media
    │
    ├─ 1. ffmpeg: convert input to temp/music.wav
    ├─ 2. audio-separator: create temp/vocals.wav and temp/instrumental.wav
    ├─ 3. faster-whisper: create temp/lyrics.srt from the vocal track
    └─ 4. ffmpeg: combine subtitles + instrumental into output/final.mp4
```

`script.py` runs these four stages in order. Intermediate files are kept in
`temp/` so that individual stages can also be inspected or rerun while tuning
the result.

## Requirements

- Python 3.11 or later
- `ffmpeg` available on `PATH`
- An NVIDIA GPU with a compatible driver/CUDA installation
- Enough disk space for the audio-separation model and Whisper model

The first model download can take some time. The source-separation script uses
`./models` as its model directory; faster-whisper can use a Hugging Face model
name such as `large-v3` or a local model directory.

## Installation

Run the following commands from the repository root. The commands create one
small environment for the orchestrator and a separate environment for each
GPU-heavy stage.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

python3 -m venv .venv-audio-split
.venv-audio-split/bin/pip install -r audio-split-env_requirements.txt

python3 -m venv .venv-whisper
.venv-whisper/bin/pip install -r whisper-env_requirements.txt
```

Create your local environment file from the template:

```bash
cp .env_example .env
```

Set these values in `.env`, using absolute paths:

```dotenv
AUDIO_SPLIT_ENV_PATH=/absolute/path/to/josue/.venv-audio-split
WHISPER_ENV_PATH=/absolute/path/to/josue/.venv-whisper
LOCAL_WHISPER_MODEL_PATH=large-v3
```

`LOCAL_WHISPER_MODEL_PATH` may instead point at an already downloaded Whisper
model directory. This is useful for offline runs or to avoid downloading the
model again.

## Create a karaoke video

1. Put exactly one supported media file in `input/`. The repository keeps
   `input/.keepit`; leave that file in place.
2. Run the orchestrator with its environment:

   ```bash
   .venv/bin/python script.py
   ```

3. Find the result at `output/final.mp4`.

The preprocessing step selects the first file it finds in `input/`, so keeping
only one source file there avoids selecting the wrong track. `ffmpeg` handles
both audio files and videos; the input video itself is not retained in the
final output.

## What each stage produces

| Stage | Script | Output |
| --- | --- | --- |
| Preprocess input | `scripts/input-preprocessing.py` | `temp/music.wav` |
| Separate audio | `scripts/audio-split.py` | `temp/vocals.wav`, `temp/instrumental.wav` |
| Transcribe lyrics | `scripts/lyrics-extract.py` | `temp/chunks/`, `temp/lyrics.srt` |
| Render video | `script.py` | `output/final.mp4` |

The final video is 1280×720 at 10 FPS, with white, uppercase subtitles at the
bottom of a dark background. Its duration follows the instrumental track.

## Subtitle extraction

The transcription stage splits the vocal audio around silence, then transcribes
each chunk with word timestamps. Each word timestamp is offset back to the
original track timeline. Overlap between padded chunks can produce duplicates,
so consecutive equal words within 0.40 seconds are removed before subtitles
are generated.

Subtitle phrases are split at pauses longer than the configured threshold or
at sentence-ending punctuation once a phrase reaches the maximum character
count. The SRT writer adds 0.1 seconds to the final word of each phrase and
converts the displayed text to uppercase.

Tune the following settings in
[`scripts/lyrics_extract_config.py`](scripts/lyrics_extract_config.py):

| Setting | Default | Purpose |
| --- | ---: | --- |
| `MODEL_SIZE` | `large-v3` | Whisper model used when no local path is supplied. |
| `LANGUAGE` | `pt` | Language passed to Whisper. |
| `MIN_SILENCE_LENGTH` | `500` ms | Required silence before audio is split into chunks. |
| `SILENCE_THRESHOLD` | `-40` dBFS | Level treated as silence. |
| `BOUNDARY_PADDING` | `500` ms | Silence preserved around each detected chunk. |
| `BEAM_SIZE` / `BEST_OF` | `10` / `10` | Whisper decoding quality settings. |
| `TEMPERATURE` | `0` | Deterministic transcription sampling. |
| `PAUSE_THRESHOLD` | `0.5` s | Pause length that ends a subtitle phrase. |
| `MAX_CHARS` | `80` | Character target required before a punctuation-based split. |
| `LYRICS_SHIFT` | `0.0` s | Global adjustment applied to every SRT timestamp. |

If lyrics appear early or late, change `LYRICS_SHIFT` in small increments and
rerun the transcription and rendering stages.

## Run individual stages

After placing a source file in `input/`, stages can be run separately from the
repository root:

```bash
python scripts/input-preprocessing.py
.venv-audio-split/bin/python scripts/audio-split.py
.venv-whisper/bin/python scripts/lyrics-extract.py /path/to/whisper-model
```

The extraction script requires its model-path argument when run directly. Use
the value configured in `.env` when invoking the full pipeline instead.

To rebuild only the video after editing `temp/lyrics.srt`, rerun the final
`ffmpeg` command in `script.py` (or rerun the full pipeline).

## Troubleshooting

- **`ffmpeg` not found:** install FFmpeg and verify that `ffmpeg -version`
  works in the shell running the project.
- **CUDA or cuDNN error:** confirm the NVIDIA driver is working with
  `nvidia-smi`, then recreate the environment for the failing stage from its
  corresponding requirements file.
- **No output or incorrect source:** ensure `input/` has exactly one media
  file besides `.keepit`.
- **Lyrics are incomplete:** check `temp/vocals.wav`; poor vocal separation
  limits transcription quality. Try adjusting the silence settings or using a
  larger/better local Whisper model.
- **Lyrics drift out of sync:** adjust `LYRICS_SHIFT` and regenerate the SRT.

## References

- [python-audio-separator](https://github.com/nomadkaraoke/python-audio-separator)
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper)
