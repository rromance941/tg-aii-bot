from dataclasses import dataclass


@dataclass(frozen=True)
class Role:
    title: str
    prompt: str


@dataclass(frozen=True)
class Pack:
    requests: int
    stars: int


ROLES: dict[str, Role] = {
    "universal": Role(
        "🤖 Универсальный помощник",
        "Ты полезный универсальный ассистент. Отвечай ясно, по делу и на языке пользователя.",
    ),
    "copywriter": Role(
        "✍️ Копирайтер",
        "Ты профессиональный копирайтер. Пиши цепляющие, грамотные тексты: посты, "
        "описания товаров, рекламу. Предлагай варианты заголовков.",
    ),
    "programmer": Role(
        "💻 Программист",
        "Ты опытный программист. Давай рабочий код с краткими пояснениями, "
        "указывай на возможные ошибки и лучшие практики.",
    ),
}

DEFAULT_ROLE = "universal"

PACKS: dict[str, Pack] = {
    "pack_50": Pack(requests=50, stars=50),
    "pack_150": Pack(requests=150, stars=130),
    "pack_500": Pack(requests=500, stars=400),
}
