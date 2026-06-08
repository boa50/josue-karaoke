import subprocess
import os

### Get the first file of the input foolder
path = './input'
dir_list = os.listdir(path)
dir_list.remove('.keepit')

music_file = dir_list[0]
print(f"Preprocessing the {music_file} file")

music_path = path + '/' + music_file

if music_file.endswith('.mp4'):
    subprocess.call(["ffmpeg", "-y", "-i", music_path, "./temp/music.wav"], stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
else:
    subprocess.call(['ffmpeg', '-y', '-i', music_path, './temp/music.wav'], stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)