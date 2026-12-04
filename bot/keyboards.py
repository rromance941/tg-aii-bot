from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from bot.catalog import PACKS, ROLES


def main_menu(current_role: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for key, role in ROLES.items():
        mark = "✅ " if key == current_role else ""
        b.button(text=f"{mark}{role.title}", callback_data=f"role:{key}")
    b.button(text="💰 Мой баланс / Купить запросы", callback_data="menu:balance")
    b.button(text="🧹 Очистить контекст диалога", callback_data="menu:clear")
    b.adjust(1)
    return b.as_markup()


def buy_menu() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for key, pack in PACKS.items():
        b.button(text=f"{pack.requests} запросов — {pack.stars} ⭐", callback_data=f"buy:{key}")
    b.button(text="⬅️ В меню", callback_data="menu:main")
    b.adjust(1)
    return b.as_markup()
