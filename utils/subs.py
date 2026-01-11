import os
from dotenv import load_dotenv
from moviepy import VideoFileClip, CompositeVideoClip, TextClip
import whisper_timestamped as whisper

load_dotenv()
output_path = os.getenv("OUTPUT_PATH")

def getTranscribedText(filename):
    audio = whisper.load_audio(filename)
    model = whisper.load_model("small", device="cpu")
    result = whisper.transcribe(model, audio, language="en")

    return result

def getTextClips(text):
    filepath = os.path.join(output_path, "final.mp4") # type: ignore
    ogClip = VideoFileClip(filepath)
    textClipsArray = []
    segments = text["segments"]
    max_chars = 10  # Adjust this based on your video width
    
    for segment in segments:
        words = segment["words"]
        i = 0
        while i < len(words):
            # Start with current word
            word_group = [words[i]]
            combined_text = words[i]["text"]
            
            # Try adding more words if they fit
            j = i + 1
            while j < len(words) and j < i + 3:  # Max 3 words
                test_text = combined_text + " " + words[j]["text"]
                if len(test_text) <= max_chars:
                    word_group.append(words[j])
                    combined_text = test_text
                    j += 1
                else:
                    break
            
            # Create text clip
            textClipsArray.append(
                TextClip(
                    "Roboto-Bold.ttf",
                    text=combined_text,
                    font_size=48,
                    stroke_color="black",
                    stroke_width=5,
                    color="white",
                    method='label',
                    margin=(18, 18),
                    size=(int(ogClip.w * 0.9), None),  # 90% of video width, auto height
                ).with_start(word_group[0]["start"])
                .with_end(word_group[-1]["end"])
                .with_position("center")
            )
            
            i = j if j > i else i + 1

    return textClipsArray


def generate_video_with_subs():
    # Load video as videoFileClip
    in_video = os.path.join(output_path, "final.mp4") # type: ignore
    out_video = os.path.join(output_path, "final_with_subs.mp4") # type: ignore
    ogClip = VideoFileClip(in_video)

    # Transcribe using whisper
    transcribedText = getTranscribedText(in_video)

    # Use transcription to generate a textClip
    textClips = getTextClips(transcribedText)

    # Combine the textClip and the videoFileClip into compositeVideoClip
    finalVideo = CompositeVideoClip([ogClip] + textClips)
    finalVideo.write_videofile(out_video)

