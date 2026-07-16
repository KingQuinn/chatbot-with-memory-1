from functools import lru_cache
from pathlib import Path

PROMPTS_FILE = Path(__file__).resolve().parent.parent / "prompts.md"

BASE_SYSTEM_PROMPT = (
    "You are a helpful AI productivity assistant with access to a memory store. "
    "Ensure all responses are grounded."
)


@lru_cache
def load_prompt_file() -> str:
    if not PROMPTS_FILE.exists():
        return ""
    return PROMPTS_FILE.read_text(encoding="utf-8").strip()


def build_system_prompt() -> str:
    extra = load_prompt_file()
    if not extra:
        return BASE_SYSTEM_PROMPT
    return f"{BASE_SYSTEM_PROMPT}\n\nAdditional instructions from prompts.md:\n{extra}"