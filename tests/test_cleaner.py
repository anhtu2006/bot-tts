import pytest
from text_cleaner import TextCleaner

def test_clean_urls():
    text = "Xem cái này nè https://youtube.com/watch?v=123 hay lắm"
    cleaned = TextCleaner.clean_text(text)
    assert "https://" not in cleaned
    assert "đường link" in cleaned

def test_clean_emojis_and_mentions():
    text = "Chào <@123456789> <:pepe:98765> hôm nay thế nào?"
    cleaned = TextCleaner.clean_text(text)
    assert "<@123456789>" not in cleaned
    assert "<:pepe:98765>" not in cleaned
    assert "Chào hôm nay thế nào?" in cleaned

def test_add_author_name():
    text = "Xin chào mọi người"
    cleaned = TextCleaner.clean_text(text, author_name="Anh Tu")
    assert cleaned == "Anh Tu nói: Xin chào mọi người"

def test_max_characters():
    long_text = "a" * 500
    cleaned = TextCleaner.clean_text(long_text, max_chars=100)
    assert len(cleaned) <= 103  # 100 + '...'
    assert cleaned.endswith("...")
