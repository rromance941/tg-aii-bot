import logging

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, LabeledPrice, Message, PreCheckoutQuery

from bot.catalog import PACKS
from bot.database import Database
from bot.keyboards import main_menu

router = Router()
log = logging.getLogger(__name__)


@router.callback_query(F.data.startswith("buy:"))
async def cb_buy(call: CallbackQuery):
    key = call.data.split(":", 1)[1]
    pack = PACKS.get(key)
    if not pack:
        await call.answer("Пакет не найден", show_alert=True)
        return
    await call.message.answer_invoice(
        title=f"{pack.requests} запросов",
        description=f"Пакет из {pack.requests} запросов к ИИ-боту",
        payload=key,
        currency="XTR",
        provider_token="",
        prices=[LabeledPrice(label=f"{pack.requests} запросов", amount=pack.stars)],
    )
    await call.answer()


@router.pre_checkout_query()
async def pre_checkout(query: PreCheckoutQuery):
    pack = PACKS.get(query.invoice_payload)
    if not pack or query.currency != "XTR" or query.total_amount != pack.stars:
        await query.answer(ok=False, error_message="Пакет недоступен, попробуйте снова.")
        return
    await query.answer(ok=True)


@router.message(F.successful_payment)
async def on_paid(message: Message, db: Database):
    sp = message.successful_payment
    pack = PACKS.get(sp.invoice_payload)
    if not pack:
        log.error("Оплата с неизвестным payload: %s", sp.invoice_payload)
        await message.answer("Платёж получен, но пакет не найден. Напишите /paysupport")
        return

    uid = message.from_user.id
    await db.get_or_create_user(uid, message.from_user.username)
    credited = await db.add_payment(
        user_id=uid,
        charge_id=sp.telegram_payment_charge_id,
        stars=sp.total_amount,
        requests=pack.requests,
    )
    if not credited:
        return

    user = await db.get_or_create_user(uid, message.from_user.username)
    await message.answer(
        f"✅ Оплата прошла! Начислено {pack.requests} запросов.\n"
        f"Ваш баланс: {user['balance']}",
        reply_markup=main_menu(user["role"]),
    )


@router.message(Command("paysupport"))
async def paysupport(message: Message):
    await message.answer(
        "По вопросам оплаты и возврата Stars напишите владельцу бота, "
        "указав ID платежа из чата с ботом."
    )
