import asyncio
import aiohttp
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import config
import database as db
import keyboards as kb

bot = Bot(token=config.bot_token.get_secret_value())
dp = Dispatcher()

class TicketState(StatesGroup):
    waiting_for_description = State()

# --- Блок API (Курс валют для імпорту Сільпо) ---
async def get_currency():
    url = "https://bank.gov.ua/NBUStatService/v1/statistichnyі/exchange?json"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=10) as response:
                # Перевіряємо, чи запит успішний
                if response.status != 200:
                    return "⚠️ Не вдалося отримати дані від НБУ."
                
                data = await response.json()
                
                # Додаткова перевірка: чи прийшов нам список
                if not isinstance(data, list):
                    return "⚠️ Помилка формату даних API."

                result = "📊 Курс валют для відділу закупівлі:\n"
                found = False
                for item in data:
                    # Перевіряємо, чи item - це словник і чи є в ньому ключі
                    if isinstance(item, dict) and 'cc' in item:
                        if item['cc'] in ['USD', 'EUR']:
                            result += f"🔹 {item['txt']}: {item['rate']:.2f} грн\n"
                            found = True
                
                return result if found else "Курси не знайдено."
    except Exception as e:
        print(f"Error fetching currency: {e}")
        return "⚠️ Сервіс валют тимчасово недоступний."
    
# --- Обробники команд ---
@dp.message(Command("start"))
async def start_handler(message: types.Message):
    await db.init_db()
    await message.answer(
        "Вітаю в Silpo Tech System! Оберіть дію на панелі:",
        reply_markup=kb.get_main_menu()
    )

@dp.message(F.text == "🍎 Акції")
async def show_currency(message: types.Message):
    currency_info = await get_currency()
    await message.answer(currency_info)

@dp.message(F.text == "📋 Мої заявки")
async def show_tickets(message: types.Message):
    async with db.aiosqlite.connect("silpo_data.db") as connection:
        async with connection.execute(
            "SELECT description, status FROM tickets WHERE user_id = ?", 
            (message.from_user.id,)
        ) as cursor:
            rows = await cursor.fetchall()
            if not rows:
                await message.answer("У вас поки немає створених заявок.")
                return
            
            report = "📝 Ваші заявки:\n"
            for row in rows:
                report += f"• {row[0]} | Статус: {row[1]}\n"
            await message.answer(report)

@dp.message(F.text == "📦 Створити заявку")
async def create_ticket(message: types.Message, state: FSMContext):
    await message.answer("Введіть опис проблеми:")
    await state.set_state(TicketState.waiting_for_description)

@dp.message(TicketState.waiting_for_description)
async def process_description(message: types.Message, state: FSMContext):
    await db.add_ticket(message.from_user.id, message.text)
    await message.answer(f"✅ Записано в базу даних Сільпо!")
    await state.clear()

async def main():
    await db.init_db()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())