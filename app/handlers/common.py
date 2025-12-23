from aiogram import Router
from aiogram.types import Message
from aiogram.filters import CommandStart, Command

router = Router()


@router.message(CommandStart())
async def start_handler(message: Message):
    await message.answer(
        "Привет! Я бот для вашей семьи. Я буду отправлять утренний дайджест с погодой, днями рождения и другими полезностями. "
        "Используйте /help для списка команд."
    )


@router.message(Command("help"))
async def help_handler(message: Message):
    help_text = (
        "Список доступных команд:\n"
        "/start - Приветственное сообщение\n"
        "/help - Справка по командам\n"
        "/set_location - Установить локацию\n"
        "/add_family - Добавить члена семьи\n"
        "/add_birthday - Добавить день рождения\n"
        "/add_task - Добавить задачу\n"
        "/tasks - Показать задачи на сегодня\n"
        "/add_dish - Добавить блюдо в меню\n"
        "/menu - Показать меню на неделю\n"
        "/today_menu - Показать меню на сегодня\n"
        "/send_morning_now - Отправить утренний дайджест вручную\n"
        "/set_morning_time - Установить время утреннего дайджеста\n"
        "/set_timezone - Установить временную зону"
    )
    await message.answer(help_text)