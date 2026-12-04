import os
from dataclasses import dataclass


def _required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Не задана переменная окружения {name}")
    return value


@dataclass(frozen=True)
class Config:
    bot_token: str
    owner_id: int
    ai_api_key: str
    ai_base_url: str
    ai_model: str
    db_path: str
    free_requests: int
    max_history: int

    @classmethod
    def from_env(cls) -> "Config":
        return cls(
            bot_token=_required("BOT_TOKEN"),
            owner_id=int(_required("OWNER_ID")),
            ai_api_key=_required("AI_API_KEY"),
            ai_base_url=os.getenv("AI_BASE_URL", "https://groq.com"),
            ai_model=os.getenv("AI_MODEL", "llama-3.3-70b-versatile"),
            db_path=os.getenv("DB_PATH", "bot.db"),
            free_requests=int(os.getenv("FREE_REQUESTS", "5")),
            max_history=int(os.getenv("MAX_HISTORY", "20")),
        )
