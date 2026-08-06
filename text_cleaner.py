import re
from typing import Optional

class TextCleaner:
    URL_REGEX = re.compile(r'https?://\S+|www\.\S+')
    DISCORD_EMOJI_REGEX = re.compile(r'<a?:[a-zA-Z0-9_]+:[0-9]+>')
    DISCORD_MENTION_REGEX = re.compile(r'<@!?(\d+)>|<@&(\d+)>|<#(\d+)>')
    CODE_BLOCK_REGEX = re.compile(r'```[\s\S]*?```|`[^`]*`')
    MULTIPLE_SPACES_REGEX = re.compile(r'\s+')

    @classmethod
    def clean_text(
        cls, 
        text: str, 
        author_name: Optional[str] = None, 
        max_chars: int = 300
    ) -> str:
        """
        Làm sạch đoạn chat trước khi chuyển đổi sang giọng đọc TTS.
        """
        if not text:
            return ""

        # 1. Bỏ khối code (codeblocks)
        cleaned = cls.CODE_BLOCK_REGEX.sub('', text)

        # 2. Thay thế URL bằng thông báo ngắn
        cleaned = cls.URL_REGEX.sub('đường link', cleaned)

        # 3. Bỏ Discord custom emojis
        cleaned = cls.DISCORD_EMOJI_REGEX.sub('', cleaned)

        # 4. Bỏ Discord mentions (user, role, channel)
        cleaned = cls.DISCORD_MENTION_REGEX.sub('', cleaned)

        # 5. Làm sạch khoảng trắng thừa và dòng trống
        cleaned = cls.MULTIPLE_SPACES_REGEX.sub(' ', cleaned).strip()

        if not cleaned:
            return ""

        # 6. Thêm tên người gửi nếu có
        if author_name:
            # Làm sạch tên người dùng nếu có ký tự lạ
            clean_author = re.sub(r'[^\w\s]', '', author_name).strip()
            if clean_author:
                cleaned = f"{clean_author} nói: {cleaned}"

        # 7. Cắt ngắn nếu vượt quá giới hạn ký tự
        if len(cleaned) > max_chars:
            cleaned = cleaned[:max_chars] + "..."

        return cleaned
