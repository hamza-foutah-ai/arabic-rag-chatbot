"""LLM providers.

ClaudeLLM calls the real Anthropic API. FakeLLM is used in tests and in
demo mode, so the project runs without an API key.
"""
import os
from typing import Protocol


class LLM(Protocol):
    def complete(self, system: str, user: str) -> str: ...


class ClaudeLLM:
    def __init__(self, model: str | None = None, max_tokens: int = 800):
        import anthropic  # imported here so tests do not need the package

        self.client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
        self.model = model or os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")
        self.max_tokens = max_tokens

    def complete(self, system: str, user: str) -> str:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        return "".join(block.text for block in response.content if block.type == "text")


class FakeLLM:
    """Demo/test stand-in: returns the context sentence that best overlaps the question."""

    def __init__(self):
        self.calls: list[tuple[str, str]] = []

    def complete(self, system: str, user: str) -> str:
        import re

        from .arabic import normalize

        self.calls.append((system, user))
        context = user.split("<context>")[1].split("</context>")[0]
        question = user.split("Question:")[-1]
        q_words = set(normalize(question).split())
        best, best_score = "", -1
        for block_no, block in enumerate(context.split("\n\n"), 1):
            for sentence in re.split(r"(?<=[.!?؟])\s+|\n", block):
                if len(sentence.strip()) < 20 or sentence.startswith("["):  # skip headings
                    continue
                words = set(normalize(sentence).split())
                # partial matches count too, so "الاجازه" matches "اجازه"
                score = sum(any(q in w or w in q for w in words) for q in q_words if len(q) > 2)
                if score > best_score:
                    best, best_score = f"{sentence.strip()} [{block_no}]", score
        return best


def get_llm() -> LLM:
    """Real Claude when an API key is set, otherwise demo mode."""
    if os.getenv("ANTHROPIC_API_KEY"):
        return ClaudeLLM()
    return FakeLLM()
