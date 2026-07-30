"""Audio chunking helpers."""

from pathlib import Path

from pydub import AudioSegment
from pydub.silence import detect_nonsilent


def split_audio_on_silence(
    audio_file,
    output_dir,
    min_silence_len=500,
    silence_thresh=-40,
    boundary_padding=500,
):
    """Export chunks around non-silent regions and return their time offsets.

    ``boundary_padding`` keeps a small amount of surrounding silence in each
    chunk, preventing speech at a detected boundary from being cut off.
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    audio = AudioSegment.from_file(audio_file)
    chunks = []

    non_silent_ranges = detect_nonsilent(
        audio,
        min_silence_len=min_silence_len,
        silence_thresh=silence_thresh,
    )
    for index, (start, end) in enumerate(non_silent_ranges):
        start = max(0, start - boundary_padding)
        end = min(len(audio), end + boundary_padding)
        filename = Path(output_dir) / f"chunk_{index:04d}.wav"
        audio[start:end].export(filename, format="wav")
        chunks.append({"file": str(filename), "offset": start / 1000.0})

    return chunks
