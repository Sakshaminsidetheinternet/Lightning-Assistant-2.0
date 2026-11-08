# ⚡ Lightning — AI Linux Assistant

> Turn plain-English requests into understandable Linux commands, with safety information before execution.

Lightning is an AI-assisted Linux productivity project. It provides both a command-line interface and a small web interface for translating user intent into shell commands.

## What it does

A user describes a task in natural language. Lightning generates a suggested Linux command, explains its purpose and presents a risk assessment. The project includes an execution layer, so review the generated command and safety behaviour carefully before running it on a real machine.

## Features represented in this repository

- Natural-language-to-Linux-command workflow using Groq / LLaMA 3.
- Command explanations and risk/safety feedback.
- CLI interface.
- Flask web interface.
- Conversation context handling.
- Dry-run related workflow.
- Separate command engine and executor modules.

## Technology

| Area | Technology |
|---|---|
| Language | Python |
| AI API | Groq (LLaMA model) |
| Web backend | Flask |
| CLI | Rich, Click |
| Frontend | HTML, CSS, JavaScript |
| Configuration | python-dotenv |

## Repository structure

```text
Lightning-Assistant-2.0/
├── core/
│   ├── engine.py
│   └── executor.py
├── templates/
│   └── index.html
├── cli.py
├── server.py
└── hello_script.sh
```

## Setup

Requirements: Python 3.10+ and a Groq API key.

```bash
git clone https://github.com/Sakshaminsidetheinternet/Lightning-Assistant-2.0.git
cd Lightning-Assistant-2.0
python -m venv .venv
# Linux / macOS
source .venv/bin/activate
# Windows PowerShell
# .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create a local environment file and configure the Groq credential using the variable expected by the application. Never commit API keys.

> Note: a requirements file and environment-variable contract were not visible in the inspected top-level file listing. If either is absent in your checkout, install the imports used by `cli.py`, `server.py` and `core/`, and document the exact variable name before publishing a release.

## Run

The repository contains a CLI entry point (`cli.py`) and Flask server (`server.py`). Inspect their argument/help options and configuration before launching:

```bash
python cli.py --help
python server.py
```

## Demo and screenshots

No verified public hosted demo or screenshots are currently linked in this repository. Add a terminal recording and a screenshot of the web interface under `docs/images/` when available.

## Safety note

This project can generate shell commands and contains an execution component. AI-generated commands can be incorrect or destructive. Review every command, prefer dry-run mode where available, avoid running with elevated privileges unless essential, and test in a disposable VM. Do not describe the executor as secure without a separate security review.

## Author

**Saksham Gupta** — [GitHub](https://github.com/Sakshaminsidetheinternet)
