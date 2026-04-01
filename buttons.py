from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎰 Слоты", callback_data="slots")],
        [InlineKeyboardButton(text="🃏 Блэкджек", callback_data="bj")],
        [InlineKeyboardButton(text="🎲 Рулетка", callback_data="roulette")],
        [InlineKeyboardButton(text="💰 Баланс", callback_data="balance")],
        [InlineKeyboardButton(text="🏆 Топ", callback_data="top")]
    ])


def bj_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🃏 Взять", callback_data="hit"),
         InlineKeyboardButton(text="✋ Стоп", callback_data="stand")]
    ])