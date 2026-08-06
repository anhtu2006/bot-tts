import io
import edge_tts
from gtts import gTTS
from typing import Optional
from config import config

class TTSEngine:
    @staticmethod
    async def generate_audio_stream(
        text: str, 
        voice: Optional[str] = None, 
        rate: str = "+0%", 
        pitch: str = "+0Hz"
    ) -> io.BytesIO:
        """
        Tạo luồng dữ liệu âm thanh (BytesIO) trực tiếp từ văn bản.
        Ưu tiên Edge-TTS (giọng chuẩn tự nhiên), tự động chuyển sang gTTS (dự phòng) nếu bị chặn 403.
        """
        audio_buffer = io.BytesIO()
        selected_voice = voice or config.DEFAULT_VOICE

        try:
            communicate = edge_tts.Communicate(text, selected_voice, rate=rate, pitch=pitch)
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_buffer.write(chunk["data"])

            if audio_buffer.tell() > 0:
                audio_buffer.seek(0)
                return audio_buffer

        except Exception as e:
            print(f"[TTSEngine Warning] Edge-TTS không phản hồi ({e}), chuyển sang gTTS dự phòng...")

        # Fallback sang gTTS nếu Edge-TTS lỗi
        audio_buffer = io.BytesIO()
        lang = "vi" if "vi" in selected_voice.lower() else "en"
        tts = gTTS(text=text, lang=lang)
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)

        return audio_buffer
