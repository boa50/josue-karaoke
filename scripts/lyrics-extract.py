from faster_whisper import WhisperModel, BatchedInferencePipeline
from datetime import timedelta

def srt_timestamp(seconds, time_shift=0):
    td = timedelta(seconds=(seconds + time_shift))

    total_seconds = int(td.total_seconds())
    milliseconds = int(td.microseconds / 1000)

    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60

    return f"{hours:02}:{minutes:02}:{secs:02},{milliseconds:03}"

voice_file_path = "./temp/vocals.wav"

model_size = "large-v3"
# model_size = "large-v3-turbo"

model = WhisperModel(
    model_size,
    device="cuda",
    compute_type="float16"
)

# batched_model = BatchedInferencePipeline(model=model)
# segments, _ = batched_model.transcribe(
#     voice_file_path, 
#     language="pt", 
#     batch_size=16, 
#     beam_size=5, 
#     word_timestamps=True
# )

segments, _ = model.transcribe(
    voice_file_path, 
    language="pt", 
    word_timestamps=True, 
    beam_size=10,
    best_of=10,
    temperature=0.0,
    vad_filter=True
)


PAUSE_THRESHOLD = 0.5  # seconds
MAX_CHARS = 80

phrases = []
current_phrase = []
current_length = 0

for segment in segments:
    words = segment.words

    for i, word in enumerate(words):

        current_phrase.append(word)
        current_length += len(word.word)

        split = False

        if i < len(words) - 1:
            gap = words[i + 1].start - word.end

            if gap > PAUSE_THRESHOLD:
                split = True
        else:
            split = True

        if current_length > MAX_CHARS and word.word.strip().endswith((".", "!", "?")):
            split = True

        if split:
            phrases.append(current_phrase)
            current_phrase = []
            current_length = 0

if current_phrase:
    phrases.append(current_phrase)    
    
        
LYRICS_SHIFT = 0 #seconds

with open("./temp/lyrics.srt", "w", encoding="utf-8") as f:
    for idx, phrase in enumerate(phrases, 1):

        start = phrase[0].start
        end = phrase[-1].end + 0.1

        text = "".join(w.word for w in phrase).strip()

        f.write(f"{idx}\n")
        f.write(
            f"{srt_timestamp(start, LYRICS_SHIFT)} --> {srt_timestamp(end, LYRICS_SHIFT)}\n"
        )
        f.write(text + "\n\n")
        
# ASS_HEADER = """
# [Script Info]
# ScriptType: v4.00+

# [V4+ Styles]
# Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding

# Style: Karaoke,Roboto,32,&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,3,0,5,10,10,10,1

# [Events]
# Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
# """
        
# def ass_timestamp(seconds):
#     h = int(seconds // 3600)
#     m = int((seconds % 3600) // 60)
#     s = int(seconds % 60)
#     cs = int((seconds - int(seconds)) * 100)

#     return f"{h}:{m:02}:{s:02}.{cs:02}"


# def build_karaoke_line(words):
#     parts = []

#     for word in words:
#         duration_cs = int(
#             (word.end - word.start) * 100
#         )

#         parts.append(
#             f"{{\\k{duration_cs}}}{word.word.strip()}"
#         )

#     return " ".join(parts)

# with open("./temp/lyrics.ass", "w", encoding="utf-8") as f:

#     f.write(ASS_HEADER)
    
#     for phrase in phrases:

#         start = ass_timestamp(phrase[0].start)
#         end = ass_timestamp(phrase[-1].end)

#         karaoke_text = build_karaoke_line(
#             phrase
#         )

#         f.write(
#             f"Dialogue: 0,{start},{end},"
#             f"Karaoke,,0,0,0,,{karaoke_text}\n"
#         )