# EduAskAI

EduAskAI is a small desktop study assistant. It can read text from PDFs on your computer, answer questions with a local language model, and create study questions from a selected PDF. It can also search the web when you explicitly ask it to.

## Features

- **Local PDF reading:** PDF text and page numbers are stored in `database/pdf_chunks.json` and searched on your computer. This does not use an embedding service or require internet.
- **Local AI:** `llama-cpp-python` runs the downloaded GGUF model in this Python process. Chat, PDF answers, explanations, and study questions use the local model.
- **Fast answers by default:** Qwen3 runs in `/no_think` mode unless a prompt includes the standalone term `yes_think`, which enables `/think` for that request.
- **Optional web search:** Start a request with `Search the web for ...` to search online and ask the local model to summarize the results. This feature needs internet.
- **Simple desktop app:** Python, Tkinter, and CustomTkinter provide the interface.

After dependencies and the model have been downloaded, PDF reading and local AI features work without internet. Scanned PDFs need OCR and are not supported by the current text extractor.

## Setup

Use `uv` to create and manage the virtual environment. The project uses Python 3.12 and a tested `llama-cpp-python` CPU wheel for Windows. See [guide.md](guide.md) for the model download steps and troubleshooting. (Create this file)

From PowerShell in this folder, run:

```powershell
uv sync
uv run python main.py
```

`uv sync` creates the project's `.venv` and installs its dependencies. The first AI response loads the local model and may take a little time. Download the model before asking the AI to answer.

## How to use it

- Add a PDF, select it, and ask: `Generate 5 questions from the PDF`.
- Ask: `According to the PDF, what is ...?` for an answer based on matching passages.
- Ask: `Explain ...` for a student-friendly explanation. If a PDF is selected, matching passages can be used as a reference.
- Ask a general question to chat with the local model, whether or not a PDF is selected.
- Type `Search the web for ...` to request an online search. If a search provider is unavailable, EduAskAI tries other providers. Other questions stay on the local model unless they use a recognized explicit web-search phrase.
- Add `yes_think` to a prompt when you want Qwen3 to use its reasoning mode for that answer. Thinking mode can take longer.

The local PDF search matches shared words, so it may miss relevant passages when a question uses different terms from the PDF. The model can make mistakes; check important answers against the cited PDF pages.

## Project structure

```text
main.py             Application entry point
app/                Desktop interface and chat widgets
agent/              Request routing and prompts
llm/client.py       Local model loading and responses
pdf/                PDF text extraction, splitting, and local search
search/             Optional internet search
utils/              Paths and small helpers
models/             Downloaded GGUF model (not committed to Git)
data/pdfs/          PDFs copied into the app
database/            Local PDF text index
guide.md             Beginner guide for setup and model download
```
