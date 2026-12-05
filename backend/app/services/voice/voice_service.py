import uuid
import base64
import json
import time
from typing import Optional, Dict, Any
from pathlib import Path

import httpx

from app.core.config import settings


class VoiceService:
    async def speech_to_text(self, audio_data: bytes, format: str = "wav") -> Dict[str, Any]:
        start = time.time()

        api_key = settings.OPENAI_API_KEY
        if not api_key:
            return {
                "text": "Voice transcription requires an API key. Configure OPENAI_API_KEY.",
                "confidence": 0,
                "processing_time_ms": 0,
                "provider": "mock",
            }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                files = {"file": ("audio." + format, audio_data, f"audio/{format}")}
                data = {"model": "whisper-1", "response_format": "json"}
                resp = await client.post(
                    "https://api.openai.com/v1/audio/transcriptions",
                    headers={"Authorization": f"Bearer {api_key}"},
                    files=files,
                    data=data,
                )
                resp.raise_for_status()
                result = resp.json()

            processing_time = int((time.time() - start) * 1000)
            return {
                "text": result.get("text", ""),
                "confidence": 1.0,
                "processing_time_ms": processing_time,
                "provider": "openai_whisper",
            }
        except Exception as e:
            return {
                "text": "",
                "confidence": 0,
                "processing_time_ms": int((time.time() - start) * 1000),
                "provider": "openai_whisper",
                "error": str(e),
            }

    async def text_to_speech(self, text: str, voice: str = "alloy", provider: str = "openai") -> Dict[str, Any]:
        start = time.time()

        if provider == "openai":
            api_key = settings.OPENAI_API_KEY
            if not api_key:
                return {"audio": None, "format": "mp3", "processing_time_ms": 0, "provider": "mock"}

            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    resp = await client.post(
                        "https://api.openai.com/v1/audio/speech",
                        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                        json={
                            "model": "tts-1",
                            "input": text,
                            "voice": voice,
                            "response_format": "mp3",
                        },
                    )
                    resp.raise_for_status()
                    audio_bytes = resp.content

                processing_time = int((time.time() - start) * 1000)
                return {
                    "audio": base64.b64encode(audio_bytes).decode("utf-8"),
                    "format": "mp3",
                    "processing_time_ms": processing_time,
                    "provider": "openai_tts",
                }
            except Exception as e:
                return {
                    "audio": None, "format": "mp3",
                    "processing_time_ms": int((time.time() - start) * 1000),
                    "provider": "openai_tts", "error": str(e),
                }

        elif provider == "elevenlabs":
            api_key = settings.__dict__.get("ELEVENLABS_API_KEY", "")
            if not api_key:
                return {"audio": None, "format": "mp3", "processing_time_ms": 0, "provider": "mock"}
            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    resp = await client.post(
                        f"https://api.elevenlabs.io/v1/text-to-speech/{voice}",
                        headers={"xi-api-key": api_key, "Content-Type": "application/json"},
                        json={"text": text, "model_id": "eleven_monolingual_v1"},
                    )
                    resp.raise_for_status()
                    audio_bytes = resp.content

                processing_time = int((time.time() - start) * 1000)
                return {
                    "audio": base64.b64encode(audio_bytes).decode("utf-8"),
                    "format": "mp3",
                    "processing_time_ms": processing_time,
                    "provider": "elevenlabs_tts",
                }
            except Exception as e:
                return {
                    "audio": None, "format": "mp3",
                    "processing_time_ms": int((time.time() - start) * 1000),
                    "provider": "elevenlabs_tts", "error": str(e),
                }

        return {"audio": None, "format": "mp3", "processing_time_ms": 0, "provider": "mock"}


voice_service = VoiceService()
