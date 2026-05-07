from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def get_main_menu():
    buttons = [
        [KeyboardButton(text="📦 Створити заявку")],
        [KeyboardButton(text="📋 Мої заявки"), KeyboardButton(text="🍎 Акції")]
    ]
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)