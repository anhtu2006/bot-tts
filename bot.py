import os
import discord
from typing import Optional
from discord.ext import commands
from discord import app_commands
from config import config
from text_cleaner import TextCleaner
from audio_queue import queue_manager

# Cấu hình Intents
intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True
intents.guilds = True

bot = commands.Bot(command_prefix=config.COMMAND_PREFIX, intents=intents)

# Quản lý cài đặt riêng cho từng Server (Guild)
# guild_settings[guild_id] = {"auto_read": bool, "voice": str, "channel_id": Optional[int]}
guild_settings = {}

def get_guild_setting(guild_id: int) -> dict:
    if guild_id not in guild_settings:
        guild_settings[guild_id] = {
            "auto_read": config.AUTO_READ_ENABLED,
            "voice": config.DEFAULT_VOICE,
            "channel_id": None  # None = Đọc tất cả các kênh chữ khi Bot ở trong kênh thoại
        }
    return guild_settings[guild_id]

@bot.event
async def on_ready():
    print(f"✅ Bot TTS đã đăng nhập thành công dưới tên: {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"⚡ Đã đồng bộ {len(synced)} lệnh Slash command.")
    except Exception as e:
        print(f"❌ Lỗi đồng bộ Slash commands: {e}")

    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.listening, 
            name="kênh chat TTS | /help"
        )
    )

@bot.event
async def on_message(message: discord.Message):
    # 1. Bỏ qua tin nhắn từ chính bot hoặc các bot khác
    if message.author.bot:
        return

    # 2. Bỏ qua nếu không nằm trong Guild (tin nhắn riêng DM)
    if not message.guild:
        return

    # 3. Bỏ qua tin nhắn là câu lệnh
    if message.content.startswith(config.COMMAND_PREFIX) or message.content.startswith("/"):
        await bot.process_commands(message)
        return

    guild_id = message.guild.id
    settings = get_guild_setting(guild_id)

    # 4. Kiểm tra chế độ Auto-Read có được bật không
    if not settings["auto_read"]:
        return

    # 5. Kiểm tra nếu có cài đặt kênh chữ cụ thể
    if settings["channel_id"] and message.channel.id != settings["channel_id"]:
        return

    # 6. Kiểm tra bot đã vào Voice Channel của Server này chưa
    raw_vc = message.guild.voice_client
    if not isinstance(raw_vc, discord.VoiceClient) or not raw_vc.is_connected():
        return
    voice_client: discord.VoiceClient = raw_vc

    # 7. Kiểm tra người gửi có nằm trong cùng Voice Channel với Bot không
    if not isinstance(message.author, discord.Member) or not message.author.voice or message.author.voice.channel != voice_client.channel:
        return

    # 8. Làm sạch nội dung tin nhắn
    author_name = message.author.display_name if config.READ_AUTHOR_NAME else None
    cleaned_text = TextCleaner.clean_text(
        text=message.content, 
        author_name=author_name, 
        max_chars=config.MAX_CHARACTERS
    )

    if not cleaned_text:
        return

    # 9. Đẩy vào hàng đợi phát âm thanh Realtime
    queue = queue_manager.get_queue(guild_id)
    await queue.add_item(cleaned_text, settings["voice"], voice_client)

    await bot.process_commands(message)


# ------------------- SLASH COMMANDS -------------------

@bot.tree.command(name="join", description="Mời Bot vào Voice Channel của bạn")
async def join(interaction: discord.Interaction):
    if not isinstance(interaction.user, discord.Member) or not interaction.user.voice or not interaction.user.voice.channel or not interaction.guild:
        await interaction.response.send_message("❌ Bạn cần ở trong một Voice Channel trước!", ephemeral=True)
        return

    channel = interaction.user.voice.channel
    raw_vc = interaction.guild.voice_client
    voice_client: Optional[discord.VoiceClient] = raw_vc if isinstance(raw_vc, discord.VoiceClient) else None

    if voice_client:
        if voice_client.channel != channel:
            await voice_client.move_to(channel)
            await interaction.response.send_message(f"🔊 Đã chuyển sang kênh thoại: **{channel.name}**")
        else:
            await interaction.response.send_message(f"🔊 Bot đã ở trong kênh: **{channel.name}** rồi!", ephemeral=True)
    else:
        await channel.connect()
        await interaction.response.send_message(f"✅ Đã tham gia kênh thoại: **{channel.name}**. Đang bật chế độ Auto-Read tin nhắn!")


@bot.tree.command(name="leave", description="Mời Bot rời khỏi Voice Channel")
async def leave(interaction: discord.Interaction):
    if not interaction.guild:
        return
    raw_vc = interaction.guild.voice_client
    voice_client: Optional[discord.VoiceClient] = raw_vc if isinstance(raw_vc, discord.VoiceClient) else None
    if voice_client and voice_client.is_connected():
        await voice_client.disconnect()
        await interaction.response.send_message("👋 Đã rời khỏi kênh thoại!")
    else:
        await interaction.response.send_message("❌ Bot hiện không ở trong kênh thoại nào!", ephemeral=True)


@bot.tree.command(name="say", description="Đọc một văn bản chỉ định")
@app_commands.describe(text="Nội dung văn bản muốn Bot đọc")
async def say(interaction: discord.Interaction, text: str):
    if not interaction.guild:
        return
    raw_vc = interaction.guild.voice_client
    voice_client: Optional[discord.VoiceClient] = raw_vc if isinstance(raw_vc, discord.VoiceClient) else None
    if not voice_client or not voice_client.is_connected():
        await interaction.response.send_message("❌ Bot chưa tham gia Voice Channel! Hãy dùng lệnh `/join` trước.", ephemeral=True)
        return

    cleaned_text = TextCleaner.clean_text(text=text, author_name=None, max_chars=config.MAX_CHARACTERS)
    if not cleaned_text:
        await interaction.response.send_message("❌ Văn bản sau khi làm sạch không có nội dung!", ephemeral=True)
        return

    settings = get_guild_setting(interaction.guild.id)
    await interaction.response.send_message(f"🗣️ Đang đọc: *\"{cleaned_text}\"*", ephemeral=True)

    queue = queue_manager.get_queue(interaction.guild.id)
    await queue.add_item(cleaned_text, settings["voice"], voice_client)


@bot.tree.command(name="voice", description="Thay đổi giọng đọc TTS (Nam / Nữ)")
@app_commands.choices(voice=[
    app_commands.Choice(name="Tiếng Việt - Giọng Nữ (Hoài Mỹ)", value="vi-VN-HoaiMyNeural"),
    app_commands.Choice(name="Tiếng Việt - Giọng Nam (Nam Minh)", value="vi-VN-NamMinhNeural"),
    app_commands.Choice(name="Tiếng Anh - Giọng Nữ (Ava)", value="en-US-AvaNeural"),
    app_commands.Choice(name="Tiếng Anh - Giọng Nam (Andrew)", value="en-US-AndrewNeural")
])
async def set_voice(interaction: discord.Interaction, voice: app_commands.Choice[str]):
    if not interaction.guild:
        return
    settings = get_guild_setting(interaction.guild.id)
    settings["voice"] = voice.value
    await interaction.response.send_message(f"🎙️ Đã đổi giọng đọc thành: **{voice.name}**")


@bot.tree.command(name="autoread", description="Bật/Tắt chế độ tự động đọc tin nhắn chat")
async def toggle_autoread(interaction: discord.Interaction):
    if not interaction.guild:
        return
    settings = get_guild_setting(interaction.guild.id)
    settings["auto_read"] = not settings["auto_read"]
    status = "BẬT" if settings["auto_read"] else "TẮT"
    await interaction.response.send_message(f"⚙️ Đã **{status}** chế độ tự động đọc tin nhắn!")


@bot.tree.command(name="help", description="Xem danh sách các lệnh của Bot TTS")
async def help_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🤖 Hướng dẫn sử dụng Bot TTS Realtime",
        description="Bot tự động phát hiện tin nhắn tiếng Việt trong chat và đọc trực tiếp vào kênh thoại của bạn với tốc độ cao.",
        color=discord.Color.blue()
    )
    embed.add_field(name="/join", value="Bot vào kênh thoại của bạn để bắt đầu đọc chat.", inline=False)
    embed.add_field(name="/leave", value="Mời Bot rời khỏi kênh thoại.", inline=False)
    embed.add_field(name="/say [văn bản]", value="Yêu cầu Bot đọc 1 câu bất kỳ.", inline=False)
    embed.add_field(name="/voice", value="Chọn giọng đọc Nam hoặc Nữ.", inline=False)
    embed.add_field(name="/autoread", value="Bật/tắt chế độ tự động đọc tin nhắn.", inline=False)
    embed.set_footer(text="Phát triển bởi Antigravity AI | Động cơ Edge-TTS")

    await interaction.response.send_message(embed=embed, ephemeral=True)


if __name__ == "__main__":
    if not config.DISCORD_TOKEN:
        print("❌ LỖI: Chưa cấu hình DISCORD_TOKEN trong biến môi trường!")
    else:
        bot.run(config.DISCORD_TOKEN)
