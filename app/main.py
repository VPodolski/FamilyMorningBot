import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from app.config import settings
from app.db.session import create_engine, create_tables
from app.scheduler import SchedulerManager


# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def main():
    # Создание асинхронного движка базы данных
    engine = create_engine(settings.database_url)
    
    # Создание таблиц
    await create_tables(engine)
    
    # Создание бота
    bot = Bot(token=settings.bot_token.get_secret_value())
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    
    # Создание и запуск планировщика
    scheduler_manager = SchedulerManager()
    await scheduler_manager.start(bot)
    
    logger.info("Бот запущен")
    
    try:
        # Запуск поллинга
        await dp.start_polling(bot)
    finally:
        scheduler_manager.stop()


if __name__ == "__main__":
    asyncio.run(main())