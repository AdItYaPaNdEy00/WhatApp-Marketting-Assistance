import elevenlabs

def generate_voice(text):
    audio = elevenlabs.generate(text=text, voice="Bella")
    elevenlabs.save(audio, "voice_message.mp3")
    return "voice_message.mp3"

"""
This script uses the ElevenLabs API to convert text into speech. 
- The function `generate_voice` takes a text string as input. 
- It calls `elevenlabs.generate` to create an audio version of the text 
  using the voice named "Bella". 
- The generated audio is saved as an MP3 file named "voice_message.mp3". 
- Finally, the function returns the filename so it can be used later. 
This is an example of text-to-speech (TTS) where written text is turned into natural-sounding audio.
"""
