# ⚡ Lightning

> **Turn plain English into safe Linux commands — instantly.**

![status](https://img.shields.io/badge/status-hackathon%20MVP-brightgreen?style=flat-square)
![python](https://img.shields.io/badge/python-3.10%2B-blue?style=flat-square)
![ai](https://img.shields.io/badge/AI-Groq%20%2B%20LLaMA%203-orange?style=flat-square)
![backend](https://img.shields.io/badge/backend-Flask-lightgrey?style=flat-square)
![license](https://img.shields.io/badge/license-MIT-purple?style=flat-square)

---

## 🚀 What is Lightning?

Lightning is an **AI-powered Linux productivity assistant**.

You describe what you want in plain English — Lightning:

* ⚡ Generates the exact Linux command
* 🧠 Explains what it does
* 🛡️ Rates how dangerous it is
* ▶️ Executes it safely

No more Googling commands. No more Stack Overflow rabbit holes.

---

## 🎯 Why this exists

Linux is powerful—but remembering commands isn’t.

Lightning removes the friction between **intent → execution**, making the terminal accessible to everyone.

---

## 🖥️ Demo

| You type           | Lightning generates                                              |
| ------------------ | ---------------------------------------------------------------- |
| `update my system` | `sudo apt update && sudo apt upgrade -y`                         |
| `install git`      | `sudo apt install git -y`                                        |
| `show disk usage`  | `df -h`                                                          |
| `who is logged in` | `who`                                                            |
| `find large files` | `find / -type f -size +100M 2>/dev/null \| sort -rh \| head -20` |

---

## ✨ Features

* 🧠 **Natural language → Linux commands** (LLaMA 3 via Groq)
* 🛡️ **Three-layer safety system**
* 💬 **Conversation memory**
* 🌐 **Web UI + CLI interface**
* 🔍 **Dry run mode**
* ⚡ **Instant execution**
* 🆓 **Free to run (Groq free tier)**

---

## 🏗️ Tech Stack

| Layer    | Technology         |
| -------- | ------------------ |
| AI       | Groq API + LLaMA 3 |
| Backend  | Flask (Python)     |
| CLI      | Rich + Click       |
| Frontend | HTML, CSS, JS      |
| Config   | python-dotenv      |

---

## 📁 Project Structure

```
lightning/
├── core/
│   ├── engine.py
│   └── executor.py
├── templates/
│   └── index.html
├── tests/
│   └── test_lightning.py
├── server.py
├── cli.py
├── requirements.txt
├── .env.example
└── README.md
```

---

## ⚡ Quick Start

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/lightning.git
cd lightning
```

### 2. Setup environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Add API key

```bash
cp .env.example .env
nano .env
```

Get your free API key: https://console.groq.com

---

### 4. Run the app

#### 🌐 Web UI

```bash
python3 server.py
```

Open: http://localhost:5000

#### 💻 CLI

```bash
python3 cli.py
```

---

## 🔌 API Reference

| Method | Endpoint         | Description               |
| ------ | ---------------- | ------------------------- |
| POST   | `/api/translate` | Convert English → command |
| POST   | `/api/execute`   | Execute command           |
| POST   | `/api/run`       | Translate + execute       |
| POST   | `/api/clear`     | Reset memory              |
| GET    | `/api/health`    | Server status             |

---

## 🛡️ Safety System

Lightning includes a **3-layer protection model**:

### 1. AI Risk Classification

* `safe` → read-only
* `moderate` → system changes
* `dangerous` → destructive actions

### 2. Hard Blocklist

Blocks commands like:

* `rm -rf /`
* `mkfs`
* `dd if=/dev/zero`
* fork bombs

### 3. Execution Control

* Confirmation required for dangerous commands
* 30s timeout
* Dry-run preview

---

## 💻 CLI Usage

```bash
python3 cli.py

python3 cli.py run "show disk usage"

python3 cli.py run "show disk usage" --execute

python3 cli.py --dry-run

python3 cli.py --auto
```

---

## 🧪 Running Tests

```bash
python3 tests/test_lightning.py
```

---

## ⚙️ Environment Variables

| Variable     | Description         |
| ------------ | ------------------- |
| GROQ_API_KEY | Required API key    |
| DRY_RUN      | Enable preview mode |
| PORT         | Server port         |
| DEBUG        | Flask debug         |

---

## 🧠 How It Works

```
User Input
   ↓
Flask Server
   ↓
AI Engine (LLaMA 3 via Groq)
   ↓
Command + Risk JSON
   ↓
Safety Layer
   ↓
Execution (subprocess)
   ↓
Output
```

---

## 🔮 Future Improvements

* SSH remote execution
* Command history & undo
* Voice input
* Plugin system
* Windows/macOS support

---

## 📜 License

MIT License — free to use and modify.

---

## 👨‍💻 Author

Built for a hackathon to simplify Linux for everyone.

> ⚡ *Stop Googling commands. Just tell Lightning what you want.*
