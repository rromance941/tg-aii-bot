import logging

from aiogram import F, Router
from aiogram.types import Message

from bot.database import Database
from bot.keyboards import buy_menu
from bot.services.ai import AIService

router = Router()
log = logging.getLogger(__name__)


def _chunks(text: str, size: int = 4000):
    for i in range(0, len(text), size):
        yield text[i : i + size]


@router.message(F.text & ~F.text.startswith("/"))
async def on_text(message: Message, db: Database, ai: AIService):
    uid = message.from_user.id
    user = await db.get_or_create_user(uid, message.from_user.username)

    if not await db.try_spend(uid):
        await message.answer(
            "😔 Запросы закончились. Пополните баланс, чтобы продолжить:",
            reply_markup=buy_menu(),
        )
        return

    await message.bot.send_chat_action(message.chat.id, "typing")
    try:
        answer = await ai.ask(uid, user["role"], message.text)
    except Exception:
        log.exception("Ошибка ИИ")
        await db.add_balance(uid, 1)
        await message.answer("⚠️ Ошибка ИИ-сервиса. Запрос возвращён на баланс, попробуйте позже.")
        return

    for part in _chunks(answer):
        await message.answer(part)
