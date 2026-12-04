from aiogram import Router
from aiogram.filters import BaseFilter, Command, CommandObject
from aiogram.types import Message

from bot.config import Config
from bot.database import Database


class IsOwner(BaseFilter):
    async def __call__(self, message: Message, config: Config) -> bool:
        return bool(message.from_user) and message.from_user.id == config.owner_id


router = Router()
router.message.filter(IsOwner())


@router.message(Command("stats"))
async def cmd_stats(message: Message, db: Database):
    s = await db.stats()
    await message.answer(
        "📊 Статистика\n"
        f"Пользователей: {s['users']}\n"
        f"Платящих: {s['payers']}\n"
        f"Платежей: {s['payments']}\n"
        f"Выручка: {s['stars']} ⭐"
    )


@router.message(Command("add_balance"))
async def cmd_add_balance(message: Message, command: CommandObject, db: Database):
    args = (command.args or "").split()
    if len(args) != 2 or not all(a.lstrip("-").isdigit() for a in args):
        await message.answer("Использование: /add_balance <user_id> <количество>")
        return
    user_id, amount = int(args[0]), int(args[1])
    if amount <= 0:
        await message.answer("Количество должно быть больше 0.")
        return
    if not await db.add_balance(user_id, amount):
        await message.answer("Пользователь не найден (он должен хотя бы раз нажать /start).")
        return
    await message.answer(f"✅ Пользователю {user_id} начислено {amount} запросов.")
    try:
        await message.bot.send_message(user_id, f"🎁 Вам начислено {amount} запросов!")
    except Exception:
        pass
