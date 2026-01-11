import os
import re
from dotenv import load_dotenv
from utils.tts import generate_audio
from pydub import AudioSegment

from utils.utils import clear_folder

load_dotenv()

def generate_tts(text, gender):
    input_path = os.getenv("INPUT_PATH")
    output_path = os.getenv("OUTPUT_PATH")
    input_audio_path = os.path.join(input_path, "audio/")  # type: ignore
    clear_folder(input_audio_path)

    if gender == "female":
        voice = "af_heart"
    else:
        voice = "am_adam"

    generate_audio(text=text, voice=voice)

    final_clip = AudioSegment.empty()
    clips_path_list = []
    for filename in os.listdir(input_audio_path):
        filepath = input_audio_path+filename
        clips_path_list.append(filepath)

    clips_path_list.sort(key=lambda x: int(re.search(r'\d+', os.path.basename(x)).group()))  # type: ignore

    for clip_path in clips_path_list:
        final_clip += AudioSegment.from_file(clip_path, format="wav")

    final_clip_path = os.path.join(output_path, "final.wav") # type: ignore

    final_clip.export(final_clip_path, format="wav")

    return len(final_clip)

