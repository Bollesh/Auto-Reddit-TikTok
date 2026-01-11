import os
import random
from dotenv import load_dotenv
from moviepy import VideoFileClip, AudioFileClip, CompositeAudioClip
from moviepy.audio.fx.AudioLoop import AudioLoop
from moviepy.audio.fx.MultiplyVolume import MultiplyVolume

load_dotenv()

def generate_video(audio_len, music):
    audio_len = audio_len/1000
    input_clips = []

    input_path = os.getenv("INPUT_PATH")
    output_path = os.getenv("OUTPUT_PATH")
    music_input_path = os.path.join(input_path, "music/") # type: ignore
    video_input_path = os.path.join(input_path, "video/") # type: ignore
    audio_input_path = os.path.join(output_path, "final.wav")  # type: ignore
    video_output_path = output_path

    for filename in os.listdir(video_input_path):
        filepath = os.path.join(video_input_path, filename)
        input_clips.append(VideoFileClip(filepath))

    in_vid = input_clips[random.randint(0, 2)]

    video_len = int(in_vid.duration)
    print(video_len)

    while True:
        rand_point = random.randint(0, video_len)
        if not rand_point + audio_len + 60 > video_len:
            break

    sub_clip = in_vid.subclipped(rand_point, rand_point+audio_len).without_audio()

    original_width = sub_clip.w
    original_height = sub_clip.h

    crop_width = int(original_height * 9/16)

    final_clip = sub_clip.cropped(
        width=crop_width, 
        height=original_height,
        x_center=original_width / 2,
        y_center=original_height / 2
    )

    # Load TTS audio
    tts_audio = AudioFileClip(audio_input_path)
    
    # Load and prepare background music
    music_clip = AudioFileClip(os.path.join(music_input_path, music))
    
    # Loop the music to match the duration
    looped_audio = music_clip.with_effects([AudioLoop(duration=tts_audio.duration)])
    
    # Reduce volume of background music
    looped_audio = looped_audio.with_effects([MultiplyVolume(0.18)])
    
    # Combine TTS and background music
    combined_audio = CompositeAudioClip([tts_audio, looped_audio])
    
    # Set the combined audio to the video
    final_clip = final_clip.with_audio(combined_audio)

    final_clip_path = os.path.join(video_output_path, "final.mp4")  # type: ignore
    final_clip.write_videofile( 
        final_clip_path,
        codec='libx264',
        audio_codec='aac',
        temp_audiofile='temp-audio.m4a',
        remove_temp=True,
        fps=sub_clip.fps
    )
    
    # Clean up
    for clip in input_clips:
        clip.close()
    tts_audio.close()
    music_clip.close()
    looped_audio.close()
    combined_audio.close()