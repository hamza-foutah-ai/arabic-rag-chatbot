# Arabic RAG Chatbot

A company assistant that answers employee and customer questions **in Arabic or English, only from the company's own documents**, with source citations. If the answer is not in the documents, it says so instead of guessing.

![Screenshot](docs/screenshot.png)

**Demo video (1 min):** [watch the chatbot answer Arabic questions from company documents](docs/arabic-rag-chatbot-demo.mp4)

## Why

Most chatbots I deploy for companies in Jordan, Saudi Arabia and the UAE need three things:

1. **Arabic that actually works.** Arabic text is written in many forms (أ / إ / ا, ة / ه, diacritics, prefixes like "بال" and "وال"). Plain keyword search misses these.
2. **No made-up answers.** HR, policy and product questions must come from approved documents.
3. **Low cost.** Search runs locally; the LLM is called only when relevant context is found.

## How it works

```
question ──► Arabic normalization ──► hybrid search ──► top chunks ──► Claude ──► answer + [sources]
                                          │
                                  nothing relevant? ──► polite "I don't know" (no LLM call)
```

| Step | File | What it does |
|---|---|---|
| Load | `ragbot/loader.py` | Reads `.md`, `.txt`, `.pdf`; splits by headings into ~600-char chunks |
| Normalize | `ragbot/arabic.py` | Unifies alef/yaa/taa marbuta, removes diacritics and tatweel, converts ٠١٢ digits, light stemming |
| Search | `ragbot/retriever.py` | TF-IDF on character n-grams + keyword overlap filter (blocks off-topic questions) |
| Answer | `ragbot/bot.py` | Builds a numbered context prompt; Claude answers in the question's language and cites `[1]`, `[2]` |
| LLM | `ragbot/llm.py` | `ClaudeLLM` (Anthropic API) or `FakeLLM` (offline demo and tests) |

## Run it

```bash
pip install -r requirements.txt

# demo mode (no API key needed)
python chat.py --ask "كم يوم الإجازة السنوية؟"

# with Claude
export ANTHROPIC_API_KEY=sk-ant-...
python chat.py                         # interactive chat
python web.py                          # web chat on http://localhost:8000
python chat.py --docs path/to/your/docs
```

## Tests

```bash
pytest -q
```

Tests cover Arabic normalization, language detection, chunking, Arabic and English retrieval, prefixed-word matching, and refusing off-topic questions without calling the LLM.

## Next steps

- Swap TF-IDF for multilingual embeddings (e.g. a vector database) for meaning-based search on large document sets
- WhatsApp channel via the WhatsApp Business API
- Conversation memory and an admin page to upload documents

## Author

**Hamza Foutah** — AI & Digital Transformation Specialist · [LinkedIn](https://www.linkedin.com/in/hamza-foutah)
