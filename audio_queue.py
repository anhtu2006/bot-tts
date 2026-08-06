import asyncio
import io
import discord
from typing import Dict, Optional
from tts_engine import TTSEngine

class AudioQueue:
    def __init__(self, guild_id: int):
        self.guild_id = guild_id
        self.queue: asyncio.Queue = asyncio.Queue()
        self.is_playing: bool = False
        self.voice_client: Optional[discord.VoiceClient] = None

    async def add_item(self, text: str, voice: str, voice_client: discord.VoiceClient):
        self.voice_client = voice_client
        await self.queue.put((text, voice))
        if not self.is_playing:
            asyncio.create_task(self._process_queue())

    async def _process_queue(self):
        if self.is_playing:
            return

        self.is_playing = True

        while not self.queue.empty():
            if not self.voice_client or not self.voice_client.is_connected():
                self.is_playing = False
                # Xóa sạch hàng đợi nếu bot bị mất kết nối
                while not self.queue.empty():
                    self.queue.get_nowait()
                break

            text, voice = await self.queue.get()

            try:
                # 1. Tạo audio buffer từ Edge-TTS
                audio_buffer: io.BytesIO = await TTSEngine.generate_audio_stream(text, voice)

                # 2. Khởi tạo FFmpegPCMAudio từ memory buffer
                audio_source = discord.FFmpegPCMAudio(audio_buffer, pipe=True)

                # 3. Tạo Event chờ nhạc phát xong
                play_done = asyncio.Event()

                def after_playing(error):
                    if error:
                        print(f"[AudioQueue Error] {error}")
                    play_done.set()

                self.voice_client.play(audio_source, after=after_playing)
                await play_done.wait()

            except Exception as e:
                print(f"[AudioQueue Exception] Lỗi phát âm thanh: {e}")
            finally:
                self.queue.task_done()

        self.is_playing = False


class QueueManager:
    def __init__(self):
        self.guild_queues: Dict[int, AudioQueue] = {}

    def get_queue(self, guild_id: int) -> AudioQueue:
        if guild_id not in self.guild_queues:
            self.guild_queues[guild_id] = AudioQueue(guild_id)
        return self.guild_queues[guild_id]

queue_manager = QueueManager()
