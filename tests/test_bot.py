from pathlib import Path

from ragbot import FakeLLM, RagBot
from ragbot.arabic import is_arabic, normalize
from ragbot.loader import split_text

DOCS = Path(__file__).parent.parent / "data" / "sample_docs"


def make_bot():
    llm = FakeLLM()
    return RagBot(str(DOCS), llm), llm


def test_normalize_unifies_arabic_forms():
    assert normalize("الإجازةُ") == normalize("الاجازه")
    assert normalize("٢٠٢٥") == "2025"


def test_language_detection():
    assert is_arabic("كم يوم الإجازة؟")
    assert not is_arabic("How long is delivery?")


def test_split_text_respects_max_size():
    chunks = split_text("a" * 1500, max_chars=600, overlap=100)
    assert all(len(c) <= 600 for c in chunks)
    assert len(chunks) >= 3


def test_arabic_question_finds_arabic_policy():
    bot, llm = make_bot()
    answer = bot.ask("كم يوم الاجازه السنويه؟")
    assert answer.grounded
    assert "hr_policy_ar.md" in answer.sources[0]
    assert "21" in llm.calls[0][1]  # the right fact was sent to the model


def test_english_question_finds_english_faq():
    bot, llm = make_bot()
    answer = bot.ask("What is the return policy?")
    assert answer.sources[0] == "product_faq_en.md"
    assert "14 days" in llm.calls[0][1]


def test_unrelated_question_is_refused_without_calling_llm():
    bot, llm = make_bot()
    answer = bot.ask("xyz qqq zzz")
    assert not answer.grounded
    assert llm.calls == []


def test_off_topic_arabic_question_is_refused():
    bot, llm = make_bot()
    answer = bot.ask("ما هي عاصمة اليابان؟")
    assert not answer.grounded and "عذراً" in answer.text
    assert llm.calls == []


def test_prefixed_arabic_words_still_match():
    bot, _ = make_bot()
    assert bot.ask("هل يوجد عمل عن بعد؟").sources == ["hr_policy_ar.md"]


def test_prompt_numbers_sources():
    bot, llm = make_bot()
    bot.ask("ساعات العمل")
    prompt = llm.calls[0][1]
    assert "[1] (source:" in prompt and "<context>" in prompt
