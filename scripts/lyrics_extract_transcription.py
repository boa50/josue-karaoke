"""Whisper transcription and word cleanup."""

from pathlib import Path

from lyrics_extract_config import BEAM_SIZE, BEST_OF, TEMPERATURE


def transcribe_chunks(model, chunks, language):
    """Transcribe chunks and adjust word timestamps to the source timeline."""
    words = []

    for chunk in chunks:
        print(f"Processing {Path(chunk['file']).name}")
        segments, _ = model.transcribe(
            chunk["file"],
            language=language,
            beam_size=BEAM_SIZE,
            best_of=BEST_OF,
            temperature=TEMPERATURE,
            vad_filter=True,
            word_timestamps=True,
        )

        for segment in segments:
            if not segment.words:
                continue
            for word in segment.words:
                word.start += chunk["offset"]
                word.end += chunk["offset"]
                words.append(word)

    words.sort(key=lambda word: word.start)
    return words


def deduplicate_words(words):
    """Remove repeated words produced in overlapping chunk regions."""
    if not words:
        return []

    cleaned = [words[0]]
    for word in words[1:]:
        previous = cleaned[-1]
        same_word = previous.word.strip().lower() == word.word.strip().lower()
        close_time = abs(previous.start - word.start) < 0.40
        if not (same_word and close_time):
            cleaned.append(word)

    return cleaned
