from utils.audio import generate_tts
from utils.video import generate_video 
from utils.subs import generate_video_with_subs

def generate_tiktok(data):
    try:
        music = data["tone"].lower() + ".mp3"
    except:
        music = "sombre.mp3"
    audio_len = generate_tts(data["post"], data["gender"])
    generate_video(audio_len, music)
    generate_video_with_subs()
