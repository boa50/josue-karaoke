from audio_separator.separator import Separator

music_file = "./temp/music.wav"

separator = Separator(
    output_dir="./temp", 
    ensemble_preset='karaoke',
    model_file_dir="./models"
)

separator.load_model()

output_names = {
    "Vocals": "vocals",
    "Instrumental": "instrumental",
}

output_files = separator.separate(
    music_file,
    output_names
)