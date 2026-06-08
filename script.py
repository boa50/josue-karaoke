import subprocess

print()
print('### PREPROCESSING INPUT ###')
subprocess.run([
    "python",
    "./scripts/input-preprocessing.py"
])

print()
print('### SPLITTING MUSIC ###')
subprocess.run([
    "/home/boa50/.pyenv/versions/3.11.11/envs/audio-split-env/bin/python",
    "./scripts/audio-split.py"
])

print()
print('### EXTRACTING LYRICS ###')
subprocess.run([
    "/home/boa50/.pyenv/versions/3.11.11/envs/whisper-env/bin/python",
    "./scripts/lyrics-extract.py"
])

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
])