import asyncio

from aiogram import Bot, Dispatcher, Router, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from db import *
from parser import get_news

TOKEN = "8629808926:AAHEIZv_Uy_w6qtmF0fy3G1pENWzIofVLZE"

bot = Bot(token=TOKEN)
dp = Dispatcher()
router = Router()


# UI
def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📰 Новости", callback_data="news")],
        [InlineKeyboardButton(text="⚙️ Настройки", callback_data="settings")]
    ])


def topic_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💻 Технологии", callback_data="topic_technology")],
        [InlineKeyboardButton(text="🎮 Игры", callback_data="topic_games")],
        [InlineKeyboardButton(text="💰 Крипто", callback_data="topic_crypto")]
    ])


def freq_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⏰ Час", callback_data="freq_3600")],
        [InlineKeyboardButton(text="📅 День", callback_data="freq_86400")]
    ])


# START
@router.message(Command("start"))
async def start(msg: types.Message):
    await add_user(msg.from_user.id)

    await msg.answer("🔥 Новостной бот", reply_markup=main_menu())


# меню
@router.callback_query(F.data == "news")
async def news_menu(cb: types.CallbackQuery):
    await cb.message.edit_text("Выбери тему:", reply_markup=topic_menu())


@router.callback_query(F.data.startswith("topic_"))
async def topic(cb: types.CallbackQuery):
    t = cb.data.split("_")[1]
    await set_topic(cb.from_user.id, t)

    await cb.message.edit_text("Выбери частоту:", reply_markup=freq_menu())


@router.callback_query(F.data.startswith("freq_"))
async def freq(cb: types.CallbackQuery):
    f = int(cb.data.split("_")[1])
    await set_frequency(cb.from_user.id, f)

    await cb.message.edit_text("✅ Готово!", reply_markup=main_menu())


# отправка новостей
async def sender():
    timers = {}  # хранит время последней рассылки для каждого пользователя

    while True:
        users = await get_users()  # получаем всех подписанных пользователей

        for uid, topic, freq in users:
            if not topic or not freq:
                continue

            now = asyncio.get_event_loop().time()
            last = timers.get(uid, 0)

            if now - last >= freq:
                news = get_news(topic)  # парсинг новостей

                if not news:
                    # если новостей нет, отправляем сообщение "ничего нового"
                    try:
                        await bot.send_message(uid, "😴 Пока нет новых важных новостей")
                    except:
                        pass
                else:
                    # отправляем новости
                    for title, link, img in news:
                        try:
                            await bot.send_message(uid, f"📰 {title}\n{link}")
                        except:
                            pass

                timers[uid] = now  # обновляем время последней рассылки

        await asyncio.sleep(15)  # ждем 15 секунд перед новой проверкой


async def main():
    await init_db()
    dp.include_router(router)
    asyncio.create_task(sender())
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())