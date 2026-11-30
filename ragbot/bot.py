"""The chatbot: retrieve relevant chunks, then ask the LLM to answer from them only."""
from dataclasses import dataclass, field

from .arabic import is_arabic
from .llm import LLM
from .loader import load_folder
from .retriever import Hit, Retriever

SYSTEM_PROMPT = """You are a company assistant. Answer ONLY from the numbered context.
Rules:
- Reply in the same language as the question (Arabic or English).
- Cite sources like [1] or [2] after the facts you use.
- If the context does not contain the answer, say you don't know and suggest contacting HR or support.
- Be short and clear."""

NO_ANSWER = {
    "ar": "عذراً، لا أجد هذه المعلومة في مستندات الشركة. يرجى التواصل مع الموارد البشرية أو الدعم.",
    "en": "Sorry, I can't find this in the company documents. Please contact HR or support.",
}


@dataclass
class Answer:
    text: str
    sources: list[str] = field(default_factory=list)
    grounded: bool = True  # False when we refused because nothing relevant was found


class RagBot:
    def __init__(self, docs_folder: str, llm: LLM, k: int = 3):
        self.retriever = Retriever(load_folder(docs_folder))
        self.llm = llm
        self.k = k

    @staticmethod
    def build_prompt(question: str, hits: list[Hit]) -> str:
        context = "\n\n".join(
            f"[{i}] (source: {h.chunk.source})\n{h.chunk.text}" for i, h in enumerate(hits, 1)
        )
        return f"<context>\n{context}\n</context>\n\nQuestion: {question}"

    def ask(self, question: str) -> Answer:
        hits = self.retriever.search(question, k=self.k)
        if not hits:  # guardrail: never let the model guess without context
            lang = "ar" if is_arabic(question) else "en"
            return Answer(NO_ANSWER[lang], grounded=False)
        text = self.llm.complete(SYSTEM_PROMPT, self.build_prompt(question, hits))
        sources = list(dict.fromkeys(h.chunk.source for h in hits))
        return Answer(text.strip(), sources)
