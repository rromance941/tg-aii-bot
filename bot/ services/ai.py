import asyncio
from collections import defaultdict

from openai import AsyncOpenAI

from bot.catalog import DEFAULT_ROLE, ROLES
from bot.config import Config


class AIService:
    def __init__(self, config: Config):
        self.client = AsyncOpenAI(
            api_key=config.ai_api_key,
            base_url=config.ai_base_url,
            timeout=60,
        )
        self.model = config.ai_model
        self.max_history = config.max_history
        self._history: dict[int, list[dict]] = defaultdict(list)
        self._locks: dict[int, asyncio.Lock] = defaultdict(asyncio.Lock)

    def clear(self, user_id: int) -> None:
        self._history.pop(user_id, None)

    async def ask(self, user_id: int, role_key: str, text: str) -> str:
        role = ROLES.get(role_key, ROLES[DEFAULT_ROLE])
        async with self._locks[user_id]:
            history = self._history[user_id]
            messages = [
                {"role": "system", "content": role.prompt},
                *history,
                {"role": "user", "content": text},
            ]
            resp = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=1024,
            )
            answer = (resp.choices[0].message.content or "").strip()
            if not answer:
                raise RuntimeError("Пустой ответ от ИИ")

            history.append({"role": "user", "content": text})
            history.append({"role": "assistant", "content": answer})
            del history[: -self.max_history]
            return answer
