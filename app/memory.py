from functools import lru_cache

from mem0 import Memory

from app.config import get_settings


@lru_cache
def get_memory() -> Memory:
    return Memory.from_config(get_settings().mem0_config)


def recall(user_id: str, query: str, limit: int = 3) -> str:
    results = get_memory().search(query=query, filters={"user_id": user_id}, limit=limit)
    entries = results.get("results", [])
    if not entries:
        return ""
    return "\n".join(f"- {entry['memory']}" for entry in entries)


def remember(user_id: str, user_message: str, assistant_reply: str) -> None:
    get_memory().add(
        [
            {"role": "user", "content": user_message},
            {"role": "assistant", "content": assistant_reply},
        ],
        user_id=user_id,
    )
