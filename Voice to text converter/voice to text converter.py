import sounddevice as sd
import numpy as np
import speech_recognition as sr
from scipy.io.wavfile import write
import threading
import queue
import datetime

sample_rate = 44100
audio_queue = queue.Queue()
recording = True

print("🎙 Recording started...")
print("Press ENTER to stop recording.\n")

# Callback function to collect audio chunks
def callback(indata, frames, time, status):
    if recording:
        audio_queue.put(indata.copy())

# Start recording in background
def record_audio():
    with sd.InputStream(samplerate=sample_rate, channels=1, dtype='int16', callback=callback):
        while recording:
            sd.sleep(100)

record_thread = threading.Thread(target=record_audio)
record_thread.start()

# Wait for user to press Enter
input()
recording = False
record_thread.join()

print("✅ Recording stopped.")

# Combine all recorded chunks
audio_data = []
while not audio_queue.empty():
    audio_data.append(audio_queue.get())

audio_data = np.concatenate(audio_data, axis=0)

# Save audio file
timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
audio_filename = f"recorded_{timestamp}.wav"
write(audio_filename, sample_rate, audio_data)

print("🔄 Converting speech to text...")

# Speech recognition
recognizer = sr.Recognizer()
with sr.AudioFile(audio_filename) as source:
    audio = recognizer.record(source)

try:
    text = recognizer.recognize_google(audio, language="en-IN")
    print("\n📝 Transcribed Text:\n")
    print(text)

    # Save as text file
    text_filename = f"transcript_{timestamp}.txt"
    with open(text_filename, "w", encoding="utf-8") as f:
        f.write(text)

    print(f"\n📄 Text saved as {text_filename}")

except sr.UnknownValueError:
    print("❌ Could not understand audio")

except sr.RequestError:
    print("❌ Could not request results (Check Internet)")
