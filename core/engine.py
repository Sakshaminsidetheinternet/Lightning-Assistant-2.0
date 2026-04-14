import os
import json
import re
from dataclasses import dataclass
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

SYSTEM_PROMPT = """You are Lightning, an expert Linux terminal assistant.
Convert natural language into safe, correct Linux commands.

Always respond with ONLY a JSON object. No explanation, no extra text.

Use this exact structure:
{
  "command": "the exact shell command to run",
  "explanation": "one simple sentence explaining what it does",
  "risk": "safe or moderate or dangerous",
  "requires_sudo": true or false
}

Risk levels:
- safe: only reads information, changes nothing (ls, df, cat, ps, ping)
- moderate: installs software, writes files, restarts services
- dangerous: deletes files, formats drives, kills system processes

Rules:
- Always use -y flag with apt so it does not ask questions
- Always use human readable flags like df -h, free -h, du -sh
- If the request is not Linux related, set command to: echo 'Not a Linux command'
"""


@dataclass
class CommandResult:
    command: str
    explanation: str
    risk: str
    requires_sudo: bool


class LightningEngine:

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError("GROQ_API_KEY not found. Check your .env file.")

        self.client = Groq(api_key=api_key)
        self.model = "llama-3.3-70b-versatile"
        self.history = []

    def translate(self, user_input: str) -> CommandResult:
        self.history.append({
            "role": "user",
            "content": user_input
        })

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                *self.history
            ],
            temperature=0.1
        )

        raw = response.choices[0].message.content.strip()

        self.history.append({
            "role": "assistant",
            "content": raw
        })

        return self._parse(raw)

    def _parse(self, raw: str) -> CommandResult:
        clean = re.sub(r"```(?:json)?|```", "", raw).strip()
        data = json.loads(clean)

        return CommandResult(
            command=data.get("command", "echo 'error'"),
            explanation=data.get("explanation", ""),
            risk=data.get("risk", "safe"),
            requires_sudo=data.get("requires_sudo", False),
        )

    def clear_history(self):
        self.history = []

    def get_suggestions(self, category: str) -> list:
        suggestions = {
            "system": [
                "update my system",
                "check memory usage",
                "show CPU usage",
                "check uptime",
            ],
            "files": [
                "show files in current directory",
                "show disk usage",
                "find large files",
            ],
            "network": [
                "show my IP address",
                "ping google",
                "show open ports",
            ],
            "packages": [
                "install git",
                "install docker",
                "list installed packages",
            ],
        }
        return suggestions.get(category, [])
