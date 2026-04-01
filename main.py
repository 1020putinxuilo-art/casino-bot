import asyncio
import random
import sqlite3
import json
from aiogram.types import WebAppData

from aiogram import Bot, Dispatcher, F
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
    FSInputFile, InputMediaPhoto, WebAppInfo,
    ReplyKeyboardMarkup, KeyboardButton
)
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import json
from aiogram import Bot, Dispatcher, F, Router
from aiogram.types import Message
from aiogram.filters import Command
router = Router()

@router.message(F.web_app_data)  # ← Это главный фильтр для данных из WebApp
async def web_app_data_handler(message: Message):
    try:
        # Данные приходят как JSON-строка в message.web_app_data.data
        data = json.loads(message.web_app_data.data)
        
        action = data.get("action")
        game = data.get("game")
        
        if action == "open_game":
            if game == "blackjack":
                await message.answer("🃏 Запускаем Блэкджек...\n\nИгра в разработке.")
                # Здесь можно открыть новую WebApp с другой ссылкой или отправить inline-кнопку
                # await message.answer("Играть в Блэкджек", reply_markup=...)
                
            elif game == "roulette":
                await message.answer("🎡 Открываем 3D Рулетку...")
                
            elif game == "slots":
                await message.answer("🎰 Запускаем игровые автоматы...")
                
            else:
                await message.answer(f"Неизвестная игра: {game}")
        else:
            await message.answer("Неизвестное действие из WebApp")
            
    except json.JSONDecodeError:
        await message.answer("Ошибка: некорректные данные от WebApp")
    except Exception as e:
        await message.answer(f"Произошла ошибка: {e}")


# Пример стартовой команды (чтобы открывать твой WebApp)
@router.message(Command("casino"))
async def cmd_casino(message: Message, bot: Bot):
    # Можно открыть WebApp через клавиатуру или напрямую
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="🎰 Открыть ULTRA CASINO",
            web_app=WebAppInfo(url="https://твоя-ссылка-на-html-файл/index.html")  # ← замени на реальную ссылку
        )]
    ])
    
    await message.answer("Добро пожаловать в ULTRA CASINO!", reply_markup=keyboard)
API_TOKEN = "8745619522:AAGGWltC2FtsI5P0MiAOmJNQ9TRakrgi2es"   

bot = Bot(token="8745619522:AAGGWltC2FtsI5P0MiAOmJNQ9TRakrgi2es", parse_mode="HTML")
dp = Dispatcher()

# ==================== БАЗА ====================
conn = sqlite3.connect("casino.db")
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    balance INTEGER DEFAULT 5000
)
""")
conn.commit()

def get_balance(uid: int) -> int:
    cur.execute("SELECT balance FROM users WHERE user_id=?", (uid,))
    row = cur.fetchone()
    if not row:
        cur.execute("INSERT INTO users VALUES (?, ?)", (uid, 5000))
        conn.commit()
        return 5000
    return row[0]

def update_balance(uid: int, amount: int):
    bal = get_balance(uid) + amount
    cur.execute("UPDATE users SET balance=? WHERE user_id=?", (bal, uid))
    conn.commit()
    return bal
@dp.message(Command("start"))
async def start_cmd(message: Message):
    bal = get_balance(message.from_user.id)
    await message.answer(
        f"🎰 <b>ULTRA CASINO</b>\n\n"
        f"Привет, <b>{message.from_user.first_name}</b>!\n"
        f"Баланс: <b>{bal}₽</b>",
        reply_markup=casino_keyboard() 

# ==================== FSM ====================
class Blackjack(StatesGroup):
    betting = State()
    playing = State()

# ==================== КЛАВИАТУРЫ ====================
def main_menu(balance: int):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🃏 Блэкджек", callback_data="bj_start")],
        [InlineKeyboardButton(text="💰 Показать баланс", callback_data="show_balance")],
        [InlineKeyboardButton(
            text="🌐 Открыть 3D Казино",
            web_app=WebAppInfo(url="https://1020putinxuilo-art.github.io/sudo-anti-admin/")
        )]
    ])def game_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🃏 Взять", callback_data="hit"),
         InlineKeyboardButton(text="✋ Хватит", callback_data="stand")],
        [InlineKeyboardButton(text="💎 Double Down (×2)", callback_data="double")]
    ])
[InlineKeyboardButton(
    text="🌐 Открыть 3D Casino",
    web_app=WebAppInfo(url="https://1020putinxuilo-art.github.io/sudo-anti-admin/")
)],
def casino_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(
                text="🎰 Открыть 3D Казино",
                web_app=WebAppInfo(url="https://твойлогин.github.io/ultra-casino-miniapp/")
            )]
        ],
        resize_keyboard=True,
        persistent=True
    )
# ==================== КАРТЫ ====================
ranks = ["2","3","4","5","6","7","8","9","10","J","Q","K","A"]
suits = ["H","S","D","C"]

def draw_card():
    return random.choice(ranks) + random.choice(suits)

def card_value(card: str) -> int:
    r = card[:-1]
    if r in ["J","Q","K"]: return 10
    if r == "A": return 11
    return int(r)

def hand_value(hand: list) -> int:
    val = sum(card_value(c) for c in hand)
    aces = sum(1 for c in hand if c[:-1] == "A")
    while val > 21 and aces:
        val -= 10
        aces -= 1
    return val

async def send_hand(message: Message, hand: list, title: str, is_dealer: bool = False, hide_second: bool = False):
    await message.answer(f"<b>{title}</b>")
    
    if is_dealer and hide_second and len(hand) >= 2:
        media = [
            InputMediaPhoto(media=FSInputFile(f"cards/{hand[0]}.png")),
            InputMediaPhoto(media=FSInputFile("cards/back.png"))
        ]
    else:
        media = [InputMediaPhoto(media=FSInputFile(f"cards/{c}.png")) for c in hand]
    
    if media:
        await message.answer_media_group(media)

# ==================== СТАРТ ====================
@dp.message(Command("start"))
async def start_cmd(message: Message):
    bal = get_balance(message.from_user.id)
    await message.answer(
        f"🎰 <b>ULTRA CASINO</b>\n\n"
        f"Привет, <b>{message.from_user.first_name}</b>!\n"
        f"Баланс: <b>{bal}₽</b>",
        reply_markup=main_menu(bal)
    )

# ==================== БЛЭКДЖЕК ====================
@dp.callback_query(F.data == "bj_start")
async def bj_start(call: CallbackQuery, state: FSMContext):
    bal = get_balance(call.from_user.id)
    await safe_edit_text(
        call,
        f"💰 <b>Блэкджек</b>\n\n"
        f"Твой баланс: <b>{bal}₽</b>\n\n"
        f"Напиши ставку (минимум 100₽):"
    )
    await state.set_state(Blackjack.betting)

@dp.message(Blackjack.betting)
async def process_bet(message: Message, state: FSMContext):
    if not message.text.isdigit():
        return await message.answer("❌ Введи число!")
    
    bet = int(message.text)
    uid = message.from_user.id
    bal = get_balance(uid)

    if bet < 100 or bet > bal:
        return await message.answer("❌ Ставка должна быть от 100₽ и не больше баланса!")

    player = [draw_card(), draw_card()]
    dealer = [draw_card(), draw_card()]

    await state.update_data(player=player, dealer=dealer, bet=bet, original_bet=bet)
    await state.set_state(Blackjack.playing)

    await send_hand(message, player, "👤 <b>ТЫ</b>")
    await send_hand(message, dealer, "🤖 <b>ДИЛЕР</b>", is_dealer=True, hide_second=True)

    await message.answer(
        f"<b>Твоя сумма:</b> {hand_value(player)}",
        reply_markup=game_keyboard()
    )

@dp.callback_query(Blackjack.playing, F.data == "hit")
async def hit(call: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    player = data["player"]
    player.append(draw_card())
    await state.update_data(player=player)

    p_val = hand_value(player)
    if p_val > 21:
        update_balance(call.from_user.id, -data["bet"])
        await call.message.answer("💥 <b>Перебор!</b> Ты проиграл.")
        await state.clear()
        return await call.message.answer("🏠 Главное меню", reply_markup=main_menu(get_balance(call.from_user.id)))

    await call.message.answer_photo(
        FSInputFile(f"cards/{player[-1]}.png"),
        caption=f"🃏 Новая карта!\n<b>Твоя сумма:</b> {p_val}"
    )

@dp.callback_query(Blackjack.playing, F.data == "stand")
async def stand(call: CallbackQuery, state: FSMContext):
    await play_dealer(call, state)

@dp.callback_query(Blackjack.playing, F.data == "double")
async def double_down(call: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    uid = call.from_user.id
    bet = data["bet"]
    bal = get_balance(uid)

    if bet * 2 > bal:
        return await call.message.answer("❌ Недостаточно средств для Double Down!")

    update_balance(uid, -bet)  # снимаем вторую ставку
    await state.update_data(bet=bet * 2, original_bet=bet)

    # сразу берём одну карту
    player = data["player"]
    player.append(draw_card())
    await state.update_data(player=player)

    p_val = hand_value(player)
    await call.message.answer_photo(
        FSInputFile(f"cards/{player[-1]}.png"),
        caption=f"💎 <b>Double Down!</b>\nНовая ставка: {bet*2}₽\nТвоя сумма: {p_val}"
    )
    if p_val > 21:
        await call.message.answer("💥 Перебор после Double Down!")
        await state.clear()
        return await call.message.answer("🏠 Главное меню", reply_markup=main_menu(get_balance(uid)))

    await play_dealer(call, state)

async def play_dealer(call: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    dealer = data["dealer"]
    player_val = hand_value(data["player"])
    bet = data["bet"]

    await call.message.answer("🤖 <b>Дилер открывает карты:</b>")
    # показываем все карты дилера
    media = [InputMediaPhoto(FSInputFile(f"cards/{c}.png")) for c in dealer]
    await call.message.answer_media_group(media)

    while hand_value(dealer) < 17:
        await asyncio.sleep(1)
        new_card = draw_card()
        dealer.append(new_card)
        await call.message.answer_photo(FSInputFile(f"cards/{new_card}.png"))

    dealer_val = hand_value(dealer)

    uid = call.from_user.id
    if dealer_val > 21 or player_val > dealer_val:
        update_balance(uid, bet)
        res = "🎉 <b>Ты выиграл!</b>"
    elif player_val == dealer_val:
        res = "🤝 <b>Ничья</b>"
    else:
        update_balance(uid, -bet)
        res = "😢 <b>Ты проиграл</b>"

    await state.clear()
    await call.message.answer(
        f"👤 {player_val} vs 🤖 {dealer_val}\n{res}\n\n"
        f"Новый баланс: <b>{get_balance(uid)}₽</b>",
        reply_markup=main_menu(get_balance(uid))
    )

@dp.callback_query(F.data == "show_balance")
async def show_balance(call: CallbackQuery):
    bal = get_balance(call.from_user.id)
    await safe_edit_text(
        call,
        f"🎰 <b>ULTRA CASINO</b>\n\n"
        f"Привет, <b>{call.from_user.first_name}</b>!\n"
        f"Текущий баланс: <b>{bal}₽</b>",
        reply_markup=main_menu(bal)
 
# ==================== ПОКАЗАТЬ БАЛАНС ====================
@dp.callback_query(F.data == "show_balance")
async def show_balance(call: CallbackQuery):
    bal = get_balance(call.from_user.id)
    
    try:
        await call.message.edit_text(
            f"🎰 <b>ULTRA CASINO</b>\n\n"
            f"Привет, <b>{call.from_user.first_name}</b>!\n"
            f"Текущий баланс: <b>{bal}₽</b>",
            reply_markup=main_menu(bal)
        )
    except Exception as e:
        # Игнорируем ошибку "message is not modified"
        if "message is not modified" not in str(e).lower():
            raise

# ==================== ОБРАБОТЧИК ИЗ MINI APP ====================
@dp.message(F.web_app_data)
async def webapp_handler(message: Message, state: FSMContext):
    try:
        data = json.loads(message.web_app_data.data)
        action = data.get("action")
        game = data.get("game")

        uid = message.from_user.id
        bal = get_balance(uid)

        if action == "open_game":
            if game == "blackjack":
                await message.answer(
                    f"🃏 <b>Блэкджек запущен из 3D Casino!</b>\n\n"
                    f"👤 {message.from_user.first_name}\n"
                    f"💰 Баланс: <b>{bal}₽</b>\n\n"
                    f"Напиши свою ставку (минимум 100₽):",
                    reply_markup=casino_keyboard()
                )
                await state.set_state(Blackjack.betting)

            elif game == "roulette":
                await message.answer(
                    "🎡 <b>3D Рулетка</b> пока в разработке.\n\nСкоро будет полноценный стол с анимацией!",
                    reply_markup=casino_keyboard()
                )

            elif game == "slots":
                await message.answer(
                    "🎰 <b>Слоты</b> с прокруткой пока в разработке.\n\nГотовим крутую 3D-версию!",
                    reply_markup=casino_keyboard()
                )

            else:
                await message.answer("🎮 Неизвестная игра выбрана.", reply_markup=casino_keyboard())

        else:
            await message.answer("✅ Данные из Mini App получены.", reply_markup=casino_keyboard())

    except json.JSONDecodeError:
        await message.answer("❌ Ошибка формата данных от Mini App.")
    except Exception as e:
        await message.answer(f"❌ Произошла ошибка: {str(e)}", reply_markup=casino_keyboard())


# ==================== ЗАПУСК БОТА ====================
async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())