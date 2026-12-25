# EduAskAI setup and model guide

This guide explains how to prepare EduAskAI on Windows. You need internet once to install Python packages and download the model. After setup, PDF reading and local AI chat work offline. Web search always needs internet.

## 1. Install Python and uv

Install Python 3.12 (64-bit) if it is not already installed. Then install `uv` using PowerShell:

```powershell
winget install --id astral-sh.uv -e
```

Close and reopen PowerShell after installing `uv`. Check that both commands are available:

```powershell
python --version
uv --version
```

The Python version should be 3.12.x. The project uses Python 3.12 because the local model library has a prebuilt CPU wheel for it.

## 2. Install project dependencies

Open PowerShell in the EduAskAI project folder and run:

```powershell
uv sync
```

This creates a `.venv` folder and installs the packages there. `uv.lock` records the selected package versions. The project pins a tested `llama-cpp-python` CPU wheel from its CPU wheel index to avoid compiling the model library from source on Windows.

## 3. Download the model file

1. Open the [Qwen3 1.7B GGUF model page](https://huggingface.co/ggml-org/Qwen3-1.7B-GGUF).
2. Open **Files and versions**.
3. Select the file named exactly `Qwen3-1.7B-Q4_K_M.gguf` and download it. It is a large file (about 1.3 GB), so wait for the download to finish.
4. In the project folder, create a folder named `models` if it does not already exist.
5. Move the downloaded file into `models`, so the full path is:

   ```text
   EduAskAI/models/Qwen3-1.7B-Q4_K_M.gguf
   ```

Make sure the file has the `.gguf` extension and is not a partial download. Do not rename it unless you also set the custom model path below.

### Put the model somewhere else (optional)

Create a file named `.env` in the project folder, or edit the existing `.env`, and set the full path to the model:

```env
EDUASKAI_MODEL_PATH=C:/Models/Qwen3-1.7B-Q4_K_M.gguf
```

Forward slashes work in Windows paths. The default path inside the project is recommended for a first setup.

## 4. Start EduAskAI

From PowerShell in the project folder, run:

```powershell
uv run python main.py
```

The first AI request loads the model into memory and may take a little while. You can then add a PDF and ask for questions from it, ask general questions, or ask the model to explain a topic. The PDF is extracted and searched locally.

To generate questions, select the PDF in the left panel and ask something like:

```text
Generate 5 questions from the PDF
```

To ask the model for information from the document:

```text
According to the PDF, what is [your question]?
```

General questions use the local model even when a PDF is selected. To use the internet, explicitly ask:

```text
Search the web for [topic]
```

EduAskAI uses Qwen3's faster `/no_think` mode by default. Add the standalone text `yes_think` anywhere in a prompt to use `/think` for that answer. Web search tries several providers if one is unavailable.

## 5. Use EduAskAI offline

After `uv sync` and the model download are complete, start the app with `uv run python main.py`. Adding and reading PDFs, generating PDF questions, and general local-model chat do not need internet. Web search needs an internet connection.

## Troubleshooting

- **Model not found:** Check that the file is named `Qwen3-1.7B-Q4_K_M.gguf` and is in the `models` folder, or check `EDUASKAI_MODEL_PATH` in `.env`.
- **Local AI library missing:** Run `uv sync` again from the project folder, then restart with `uv run python main.py`.
- **The model does not load:** Check that the download completed and that the computer has enough free memory. Try downloading the file again if it is incomplete.
- **The PDF has no readable text:** The PDF may contain scanned page images. The current app extracts existing text and does not include OCR.
- **Web search fails:** Check the internet connection, proxy, or firewall. EduAskAI tries multiple search providers and shows provider errors if all of them fail. Local PDF reading and local AI do not depend on web search.
