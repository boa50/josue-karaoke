# Josue Karaoke

Josué is an app to convert any song into a Karaoke style.

The project was build using Python 3.11

### Repositories reference

Audio split: https://github.com/nomadkaraoke/python-audio-separator

Voice to text: https://github.com/SYSTRAN/faster-whisper


### Installations

**Audio split:** pip install audio-separator[gpu]

**Voice to text**
- pip install faster-whisper
- pip install nvidia-cublas-cu12 nvidia-cudnn-cu12==9.*

### Useful info

To get the local model cached for whisper, you can use the command `find ~/.cache -iname "*large-v3*"` and `ls -R /path/to/your/model`