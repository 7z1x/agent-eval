"""All settings live here."""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

KNOWLEDGE_FILE = ROOT / "data" / "knowledge.txt"
SCENARIOS_FILE = ROOT / "data" / "scenarios.json"
GOLDEN_FILE = ROOT / "data" / "golden_examples.json"
CONVERSATION_FILE = ROOT / "results" / "conversation.json"
REPORT_FILE = ROOT / "results" / "report.json"

JUDGE_MODEL = "gemini-3.5-flash-lite"
WS_URL = os.getenv("CHATBOT_WS_URL", "ws://127.0.0.1:8000/ws")
WEBHOOK_URL = os.getenv("CHATBOT_WEBHOOK_URL", "http://127.0.0.1:8000/webhook/evaluations")


def env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"{name} is missing in the .env file")
    return value
