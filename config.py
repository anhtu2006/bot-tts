import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    DISCORD_TOKEN: str = os.getenv("DISCORD_TOKEN", "")
    DEFAULT_VOICE: str = os.getenv("DEFAULT_VOICE", "vi-VN-HoaiMyNeural")
    ALTERNATIVE_VOICE: str = os.getenv("ALTERNATIVE_VOICE", "vi-VN-NamMinhNeural")
    MAX_CHARACTERS: int = int(os.getenv("MAX_CHARACTERS", "300"))
    COMMAND_PREFIX: str = os.getenv("COMMAND_PREFIX", "!")
    AUTO_READ_ENABLED: bool = os.getenv("AUTO_READ_ENABLED", "true").lower() == "true"
    READ_AUTHOR_NAME: bool = os.getenv("READ_AUTHOR_NAME", "true").lower() == "true"

    # Danh sách giọng đọc phổ biến hỗ trợ
    AVAILABLE_VOICES = {
        "nu": "vi-VN-HoaiMyNeural",
        "nam": "vi-VN-NamMinhNeural",
        "en_female": "en-US-AvaNeural",
        "en_male": "en-US-AndrewNeural"
    }

config = Config()
