from aiogram.fsm.state import StatesGroup, State

class Deposit(StatesGroup):
    waiting_amount = State()

class Withdraw(StatesGroup):
    waiting_wallet = State()
    waiting_amount = State()