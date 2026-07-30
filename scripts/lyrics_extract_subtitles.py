"""Subtitle phrase and SRT generation helpers."""

from datetime import timedelta


def srt_timestamp(seconds, shift=0):
    """Format a time in seconds as an SRT timestamp."""
    timestamp = timedelta(seconds=seconds + shift)
    total_seconds = int(timestamp.total_seconds())
    milliseconds = timestamp.microseconds // 1000

    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    return f"{hours:02}:{minutes:02}:{secs:02},{milliseconds:03}"


def build_phrases(words, pause_threshold=0.5, max_chars=80):
    """Group timestamped words into readable subtitle phrases."""
    phrases = []
    phrase = []
    char_count = 0

    for index, word in enumerate(words):
        phrase.append(word)
        char_count += len(word.word)
        is_last_word = index == len(words) - 1
        has_pause = not is_last_word and words[index + 1].start - word.end > pause_threshold
        ends_long_sentence = char_count >= max_chars and word.word.strip().endswith((".", "!", "?"))

        if is_last_word or has_pause or ends_long_sentence:
            phrases.append(phrase)
            phrase = []
            char_count = 0

    return phrases


def write_srt(filename, phrases, shift=0):
    """Write subtitle phrases to an uppercase SRT file."""
    with open(filename, "w", encoding="utf8") as output:
        for index, phrase in enumerate(phrases, 1):
            start = phrase[0].start
            end = phrase[-1].end + 0.1
            text = "".join(word.word for word in phrase).strip().upper()

            output.write(f"{index}\n")
            output.write(f"{srt_timestamp(start, shift)} --> {srt_timestamp(end, shift)}\n")
            output.write(f"{text}\n\n")
