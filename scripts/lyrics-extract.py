"""Extract timestamped lyrics from a vocals track."""

import sys

from faster_whisper import WhisperModel
from lyrics_extract_audio import split_audio_on_silence
from lyrics_extract_config import (
    BOUNDARY_PADDING,
    CHUNKS_DIR,
    LANGUAGE,
    LYRICS_SHIFT,
    MAX_CHARS,
    MIN_SILENCE_LENGTH,
    MODEL_SIZE,
    OUTPUT_SRT,
    PAUSE_THRESHOLD,
    SILENCE_THRESHOLD,
    VOICE_FILE,
)
from lyrics_extract_subtitles import build_phrases, write_srt
from lyrics_extract_transcription import deduplicate_words, transcribe_chunks


def main():
    model_path = sys.argv[1] if sys.argv[1] != "" else MODEL_SIZE
    model = WhisperModel(model_path, device="cuda", compute_type="float16")
    
    chunks = split_audio_on_silence(
        VOICE_FILE,
        CHUNKS_DIR,
        min_silence_len=MIN_SILENCE_LENGTH,
        silence_thresh=SILENCE_THRESHOLD,
        boundary_padding=BOUNDARY_PADDING,
    )
    print(f"{len(chunks)} chunks created")

    words = transcribe_chunks(model, chunks, language=LANGUAGE)
    print(f"{len(words)} words before deduplication")

    words = deduplicate_words(words)
    print(f"{len(words)} words after deduplication")

    phrases = build_phrases(
        words,
        pause_threshold=PAUSE_THRESHOLD,
        max_chars=MAX_CHARS,
    )
    print(f"{len(phrases)} subtitle phrases")

    write_srt(OUTPUT_SRT, phrases, shift=LYRICS_SHIFT)
    print(f"SRT written to {OUTPUT_SRT}")


if __name__ == "__main__":
    main()
