from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message

from bot.catalog import ROLES
from bot.database import Database
from bot.keyboards import buy_menu, main_menu
from bot.services.ai import AIService

router = Router()


def menu_text(user) -> str:
    role = ROLES[user["role"]].title
    return (
        f"Роль: {role}\n"
        f"Остаток запросов: {user['balance']}\n\n"
        "Выберите роль или просто напишите вопрос."
    )


async def _safe_edit(call: CallbackQuery, text: str, markup) -> None:
    try:
        await call.message.edit_text(text, reply_markup=markup)
    except TelegramBadRequest:
        pass


@router.message(CommandStart())
@router.message(Command("menu"))
async def cmd_start(message: Message, db: Database):
    user = await db.get_or_create_user(message.from_user.id, message.from_user.username)
    await message.answer(
        "👋 Привет! Я ИИ-ассистент.\n"
        f"Новым пользователям дарим бесплатные запросы.\n\n{menu_text(user)}",
        reply_markup=main_menu(user["role"]),
    )


@router.callback_query(F.data == "menu:main")
async def cb_main(call: CallbackQuery, db: Database):
    user = await db.get_or_create_user(call.from_user.id, call.from_user.username)
    await _safe_edit(call, menu_text(user), main_menu(user["role"]))
    await call.answer()


@router.callback_query(F.data.startswith("role:"))
async def cb_role(call: CallbackQuery, db: Database, ai: AIService):
    role_key = call.data.split(":", 1)[1]
    if role_key not in ROLES:
        await call.answer("Неизвестная роль", show_alert=True)
        return
    await db.get_or_create_user(call.from_user.id, call.from_user.username)
    await db.set_role(call.from_user.id, role_key)
    ai.clear(call.from_user.id)
    user = await db.get_or_create_user(call.from_user.id, call.from_user.username)
    await _safe_edit(call, menu_text(user), main_menu(user["role"]))
    await call.answer(f"Роль: {ROLES[role_key].title}")


@router.callback_query(F.data == "menu:balance")
async def cb_balance(call: CallbackQuery, db: Database):
    user = await db.get_or_create_user(call.from_user.id, call.from_user.username)
    await _safe_edit(
        call,
        f"💰 Ваш баланс: {user['balance']} запросов.\n\nПополнить через Telegram Stars:",
        buy_menu(),
    )
    await call.answer()


@router.callback_query(F.data == "menu:clear")
async def cb_clear(call: CallbackQuery, ai: AIService):
    ai.clear(call.from_user.id)
    await call.answer("Контекст диалога очищен ✅", show_alert=True)
