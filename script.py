import os
import subprocess

from dotenv import load_dotenv

load_dotenv()

AUDIO_SPLIT_ENV_PATH = os.getenv("AUDIO_SPLIT_ENV_PATH")
WHISPER_ENV_PATH = os.getenv("WHISPER_ENV_PATH")
LOCAL_WHISPER_MODEL_PATH = os.getenv("LOCAL_WHISPER_MODEL_PATH")

print()
print('### PREPROCESSING INPUT ###')
subprocess.run([
    "python",
    "./scripts/input-preprocessing.py"
], check=False)

print()
print('### SPLITTING MUSIC ###')
subprocess.run([
    f"{AUDIO_SPLIT_ENV_PATH}/bin/python",
    "./scripts/audio-split.py"
], check=False)

print()
print('### EXTRACTING LYRICS ###')
subprocess.run([
    f"{WHISPER_ENV_PATH}/bin/python",
    "./scripts/lyrics-extract.py",
    str(LOCAL_WHISPER_MODEL_PATH)
], check=False)

print()
print('### CREATING VIDEO ###')
subprocess.run([
    "ffmpeg",
    "-y",
    "-f", "lavfi",
    "-i", "color=c=0x0c0d0d:s=1280x720:r=10",
    "-i", "./temp/instrumental.wav",
    "-vf", "subtitles=./temp/lyrics.srt:force_style='Alignment=10,Fontname=Roboto,FontSize=36,Bold=1,PrimaryColour=&HFFFFFF&,OutlineColour=&H000000&,Outline=0.5'",
    # "-vf", "ass=./temp/lyrics.ass",
    "-shortest",
    "-c:v", "libx264",
    "-c:a", "aac",
    "./output/final.mp4"
], check=False)