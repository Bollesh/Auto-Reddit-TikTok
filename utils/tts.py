from kokoro import KPipeline
from IPython.display import display, Audio
import soundfile as sf

def generate_audio(text, voice, speed=1):
    pipeline = KPipeline(lang_code='a')
    generator = pipeline(text, voice=voice, speed=speed)
    for i, (gs, ps, audio) in enumerate(generator):
        print(i, gs, ps)
        display(Audio(data=audio, rate=24000, autoplay=i==0))
        sf.write(f'input/audio/{i}.wav', audio, 24000)