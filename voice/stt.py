import sounddevice as sd
import numpy as np
import tempfile
import soundfile as sf
from faster_whisper import WhisperModel

model = WhisperModel("base", compute_type="int8")

def listen():
    print("🎤 Listening...")

    duration = 5
    samplerate = 16000

    audio = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=1)
    sd.wait()

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        sf.write(f.name, audio, samplerate)

        segments, _ = model.transcribe(f.name)

        text = ""
        for segment in segments:
            text += segment.text

    return text.strip()