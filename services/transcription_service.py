import os
import logging
import tempfile
import subprocess
from openai import OpenAI

from services.llm_config import TRANSCRIPTION_MODEL

logger = logging.getLogger(__name__)


class TranscriptionService:
    def __init__(self):
        self.client = None
        self._initialize()

    def _initialize(self):
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            logger.warning("OPENAI_API_KEY missing. TranscriptionService disabled.")
            return
        try:
            self.client = OpenAI(api_key=api_key)
            logger.info("TranscriptionService initialized successfully.")
        except Exception as e:
            logger.error(f"TranscriptionService initialization failed: {e}")

    def transcribe(self, audio_bytes: bytes, language: str = "en", filename: str = "recording.webm") -> dict:
        if not self.client:
            return {"error": "Transcription service not available", "text": ""}

        if len(audio_bytes) > 20 * 1024 * 1024:
            return {"error": "Audio file too large (max 20MB)", "text": ""}

        ext = os.path.splitext(filename)[1] if filename else ".webm"
        if not ext:
            ext = ".webm"

        input_path = None
        wav_path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as f:
                f.write(audio_bytes)
                input_path = f.name

            wav_path = input_path.rsplit(".", 1)[0] + ".wav"
            result = subprocess.run(
                ["ffmpeg", "-y", "-i", input_path, "-ar", "16000", "-ac", "1", "-f", "wav", wav_path],
                capture_output=True, timeout=30
            )

            if result.returncode != 0:
                logger.error(f"ffmpeg conversion failed: {result.stderr.decode()}")
                return {"error": "Audio conversion failed", "text": ""}

            transcription_lang = "ar" if language == "ar" else "en"

            with open(wav_path, "rb") as audio_file:
                transcript = self.client.audio.transcriptions.create(
                    model=TRANSCRIPTION_MODEL,
                    file=audio_file,
                    language=transcription_lang
                )

            return {"text": transcript.text, "error": None}

        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            return {"error": str(e), "text": ""}
        finally:
            for path in [input_path, wav_path]:
                if path and os.path.exists(path):
                    try:
                        os.remove(path)
                    except OSError:
                        pass
