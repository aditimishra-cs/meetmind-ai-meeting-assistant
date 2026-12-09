from pathlib import Path
from groq import Groq

def transcribe_audio(audio_path: Path) -> str:
    """Transcribe an audio recording using Groq Whisper."""
    client = Groq()
    with audio_path.open("rb") as audio_file:
        result = client.audio.transcriptions.create(
            model="whisper-large-v3-turbo",
            file=audio_file,
            response_format="text",
        )
    return result if isinstance(result, str) else result.text
