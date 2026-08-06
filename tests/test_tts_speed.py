import time
import pytest
import asyncio
from tts_engine import TTSEngine

@pytest.mark.asyncio
async def test_tts_generation_speed():
    start_time = time.time()
    text = "Xin chào, đây là bài kiểm tra tốc độ chuyển đổi giọng đọc realtime."
    
    audio_buffer = await TTSEngine.generate_audio_stream(text)
    duration = time.time() - start_time
    
    # Kiểm tra audio_buffer không rỗng
    audio_bytes = audio_buffer.getvalue()
    assert len(audio_bytes) > 0, "Audio buffer không được rỗng"
    
    # Thời gian phản hồi phải nhỏ hơn 5 giây
    print(f"\n⏱️ Thời gian tạo TTS stream: {duration:.3f}s (Buffer size: {len(audio_bytes)} bytes)")
    assert duration < 5.0, f"Tốc độ phản hồi quá chậm: {duration:.3f}s"
