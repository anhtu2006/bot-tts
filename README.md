# Bot Text-to-Speech (TTS) Realtime Discord

Bot Discord chuyển đổi tin nhắn văn bản thành giọng nói tiếng Việt tự nhiên thời gian thực (Auto-Read Realtime Mode), được tối ưu hóa sẵn sàng triển khai trên Heroku.

## Tính năng nổi bật

- ⚡ **Auto-Read Realtime**: Tự động phát hiện tin nhắn tiếng Việt mới trong kênh chat và phát âm thanh vào Voice Channel tức thì (Latency < 1s).
- 🔊 **Động cơ TTS kép (Edge-TTS + gTTS)**: Sử dụng giọng đọc tự nhiên từ Microsoft Edge (`vi-VN-HoaiMyNeural`, `vi-VN-NamMinhNeural`) và tự động fallback sang `gTTS` nếu mạng chập chờn.
- 🧹 **Text Cleaner**: Tự động lọc sạch đường dẫn URL, custom emoji, Discord mentions và ký tự rác trước khi phát âm thanh.
- 🔄 **Async Audio Queue**: Hàng đợi âm thanh bất đồng bộ giúp xử lý nhiều tin nhắn gửi liên tục mượt mà không bị ngắt hoặc đè giọng.
- 🚀 **Heroku Ready**: Cấu hình sẵn `Procfile`, `runtime.txt` và `in-memory audio buffer` (RAM) phù hợp với đĩa tạm ephemeral của Heroku.

---

## Cấu trúc dự án

```text
bot-tts/
├── bot.py               # Main Discord Bot Application & Slash Commands
├── audio_queue.py       # Quản lý hàng đợi âm thanh bất đồng bộ (Async Queue)
├── tts_engine.py        # Động cơ chuyển đổi văn bản sang luồng âm thanh BytesIO
├── text_cleaner.py      # Bộ lọc và làm sạch nội dung tin nhắn chat
├── config.py            # Cấu hình biến môi trường
├── requirements.txt     # Danh sách thư viện Python
├── Procfile             # Cấu hình Heroku Worker Process
├── pyrefly.toml         # Cấu hình Linter IDE
└── tests/               # Bộ unit tests (Pytest)
```

---

## Hướng dẫn cài đặt & Chạy cục bộ (Local)

### 1. Yêu cầu hệ thống
- Python 3.10 trở lên
- FFmpeg (đã cài đặt trong PATH của hệ thống)

### 2. Cài đặt môi trường
```bash
git clone https://github.com/anhtu2006/bot-tts.git
cd bot-tts

# Tạo môi trường ảo
python3 -m venv .venv
source .venv/bin/activate

# Cài đặt thư viện
pip install -r requirements.txt
```

### 3. Cấu hình biến môi trường
Tạo file `.env` từ `.env.example`:
```bash
cp .env.example .env
```
Cập nhật `DISCORD_TOKEN` trong `.env` bằng Bot Token của bạn.

### 4. Khởi chạy Bot & Test
```bash
# Chạy unit tests
pytest -s

# Khởi chạy Bot
python bot.py
```

---

## Hướng dẫn triển khai trên Heroku

1. **Đăng nhập và tạo Heroku App**:
   ```bash
   heroku create ten-bot-cua-ban
   ```

2. **Thêm FFmpeg Buildpack** (Bắt buộc cho Discord Voice):
   ```bash
   heroku buildpacks:add --index 1 https://github.com/jonathanong/heroku-buildpack-ffmpeg.git
   heroku buildpacks:add --index 2 heroku/python
   ```

3. **Cấu hình Token trên Heroku**:
   ```bash
   heroku config:set DISCORD_TOKEN="YOUR_DISCORD_BOT_TOKEN_HERE"
   ```

4. **Deploy và Bật Worker Dyno**:
   ```bash
   git push heroku main
   heroku ps:scale worker=1
   ```

---

## Lệnh Slash Commands trong Discord

- `/join`: Mời Bot vào Voice Channel hiện tại của bạn.
- `/leave`: Rời khỏi Voice Channel.
- `/say [văn bản]`: Yêu cầu Bot đọc một câu chỉ định.
- `/voice`: Chọn giọng đọc Nam hoặc Nữ.
- `/autoread`: Bật/tắt chế độ tự động đọc tin nhắn.
- `/help`: Xem hướng dẫn sử dụng.

---

## License

Dự án phát hành theo giấy phép [MIT](LICENSE).
