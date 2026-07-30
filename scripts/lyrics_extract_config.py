"""Settings for the lyrics extraction pipeline."""

VOICE_FILE = "./temp/vocals.wav"
CHUNKS_DIR = "./temp/chunks"
OUTPUT_SRT = "./temp/lyrics.srt"

MODEL_SIZE = "large-v3"
LANGUAGE = "pt"

MIN_SILENCE_LENGTH = 500  # milliseconds
SILENCE_THRESHOLD = -40  # dBFS
BOUNDARY_PADDING = 500  # milliseconds

BEAM_SIZE = 10
BEST_OF = 10
TEMPERATURE = 0

PAUSE_THRESHOLD = 0.5
MAX_CHARS = 80
LYRICS_SHIFT = 0.0
