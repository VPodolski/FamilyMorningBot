from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import logging
from aiogram import Bot
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import pytz
from datetime import time

from app.models import Chat
from app.services import DigestService
from app.db.session import create_engine, create_session_maker
from app.config import settings

logger = logging.getLogger(__name__)


class SchedulerManager:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.digest_service = DigestService()
        self.engine = create_engine(settings.database_url)
        self.bot = None

    async def start(self, bot: Bot):
        """Запуск планировщика и создание задач для всех чатов"""
        self.bot = bot
        self.scheduler.start()
        
        # Создание сессии для получения чатов
        async with AsyncSession(self.engine) as session:
            # Получаем все чаты из базы данных
            result = await session.execute(select(Chat))
            chats = result.scalars().all()
            
            # Создаем задачу для каждого чата
            for chat in chats:
                self._add_job_for_chat(chat)
        
        logger.info("Планировщик запущен и задачи для всех чатов созданы")

    def stop(self):
        """Остановка планировщика"""
        self.scheduler.shutdown()
        logger.info("Планировщик остановлен")

    def _add_job_for_chat(self, chat: Chat):
        """Добавление задачи для конкретного чата"""
        # Определяем временную зону чата
        try:
            chat_timezone = pytz.timezone(chat.timezone)
        except pytz.exceptions.UnknownTimeZoneError:
            # Если временная зона неизвестна, используем временную зону по умолчанию
            chat_timezone = pytz.timezone(settings.timezone)
        
        # Создаем cron-триггер с учетом времени и временной зоны чата
        job_id = f"morning_digest_{chat.chat_id}"
        
        # Удаляем старую задачу, если она существует
        if self.scheduler.get_job(job_id):
            self.scheduler.remove_job(job_id)
        
        # Добавляем новую задачу
        self.scheduler.add_job(
            self._send_morning_digest,
            CronTrigger(
                hour=chat.morning_time.hour,
                minute=chat.morning_time.minute,
                timezone=chat_timezone
            ),
            id=job_id,
            name=f'Утренний дайджест для чата {chat.title}',
            replace_existing=True,
            args=[chat.chat_id]
        )
        
        logger.info(f"Задача утреннего дайджеста создана для чата {chat.chat_id} на {chat.morning_time} в таймзоне {chat_timezone}")

    async def _send_morning_digest(self, chat_id: str):
        """Отправка утреннего дайджеста в указанный чат"""
        logger.info(f"Отправка утреннего дайджеста в чат {chat_id}")
        
        try:
            # Создание сессии для получения информации о чате и данных для дайджеста
            async with AsyncSession(self.engine) as session:
                # Получаем чат из базы данных
                result = await session.execute(select(Chat).where(Chat.chat_id == chat_id))
                chat = result.scalar_one_or_none()
                
                if not chat:
                    logger.error(f"Чат с ID {chat_id} не найден в базе данных")
                    return
                
                # Генерируем дайджест
                digest_text = await self.digest_service.build_morning_digest(session, chat)
                
                # Отправляем сообщение в чат
                if self.bot:
                    await self.bot.send_message(chat_id=chat_id, text=digest_text, parse_mode="HTML")
                    logger.info(f"Утренний дайджест успешно отправлен в чат {chat_id}")
                else:
                    logger.error("Бот не инициализирован")
        except Exception as e:
            logger.error(f"Ошибка при отправке утреннего дайджеста в чат {chat_id}: {e}")

    async def update_chat_morning_time(self, chat_id: str, new_time: time):
        """Обновление времени утреннего дайджеста для конкретного чата и пересоздание задачи"""
        # Сначала обновляем время в базе данных
        async with AsyncSession(self.engine) as session:
            result = await session.execute(select(Chat).where(Chat.chat_id == chat_id))
            chat = result.scalar_one_or_none()
            
            if chat:
                chat.morning_time = new_time
                await session.commit()
                await session.refresh(chat)
                
                # Пересоздаем задачу для этого чата
                self._add_job_for_chat(chat)
                
                logger.info(f"Время утреннего дайджеста для чата {chat_id} обновлено на {new_time}")
            else:
                logger.error(f"Чат с ID {chat_id} не найден для обновления времени дайджеста")