import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent

load_dotenv(ROOT / ".env")

LLM_BASE_URL = os.getenv("LLM_BASE_URL")
LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL")

MAX_STEPS = max(1, int(os.getenv("MAX_STEPS", "6")))
MAX_TOKENS = 2048

ENABLE_RAG = os.getenv("ENABLE_RAG", "1") == "1"
