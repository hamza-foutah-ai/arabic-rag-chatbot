"""Command-line chat.

    python chat.py                      # uses data/sample_docs
    python chat.py --docs path/to/docs  # your own documents
    python chat.py --ask "كم يوم الإجازة السنوية؟"
"""
import argparse

from ragbot import RagBot, get_llm
from ragbot.llm import FakeLLM


def main() -> None:
    parser = argparse.ArgumentParser(description="Arabic/English RAG chatbot")
    parser.add_argument("--docs", default="data/sample_docs")
    parser.add_argument("--ask", help="ask one question and exit")
    args = parser.parse_args()

    llm = get_llm()
    if isinstance(llm, FakeLLM):
        print("(demo mode: set ANTHROPIC_API_KEY to use Claude)\n")
    bot = RagBot(args.docs, llm)

    questions = [args.ask] if args.ask else iter(lambda: input("You: ").strip(), "exit")
    for q in questions:
        if not q:
            continue
        answer = bot.ask(q)
        print(f"Bot: {answer.text}")
        if answer.sources:
            print(f"     sources: {', '.join(answer.sources)}")
        print()


if __name__ == "__main__":
    main()
