from typing import List, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository import BirthdayRepository
from app.models import Birthday


class BirthdayService:
    def __init__(self):
        self.birthday_repo = BirthdayRepository()

    async def add_birthday(
        self, 
        session: AsyncSession, 
        chat_id: str, 
        member_name: str, 
        day: int, 
        month: int, 
        year: Optional[int] = None
    ) -> Birthday:
        """Добавить день рождения"""
        return await self.birthday_repo.create(session, chat_id, member_name, day, month, year)

    async def get_birthdays(self, session: AsyncSession, chat_id: str) -> List[Birthday]:
        """Получить все дни рождения для чата"""
        return await self.birthday_repo.get_by_chat_id(session, chat_id)

    async def get_birthday(self, session: AsyncSession, birthday_id: int) -> Optional[Birthday]:
        """Получить день рождения по ID"""
        return await self.birthday_repo.get_by_id(session, birthday_id)

    async def remove_birthday(self, session: AsyncSession, birthday_id: int) -> bool:
        """Удалить день рождения"""
        return await self.birthday_repo.delete(session, birthday_id)

    async def get_upcoming_birthdays(self, session: AsyncSession, chat_id: str, days: int = 7) -> List[Birthday]:
        """Получить предстоящие дни рождения в течение указанного количества дней"""
        all_birthdays = await self.get_birthdays(session, chat_id)
        upcoming_birthdays = []
        today = datetime.now()
        
        for birthday in all_birthdays:
            # Создаем дату дня рождения для текущего года
            try:
                birthday_date = datetime(today.year, birthday.month, birthday.day)
                # Если день рождения уже прошел в этом году, смотрим на следующий год
                if birthday_date < today:
                    birthday_date = datetime(today.year + 1, birthday.month, birthday.day)
                
                # Проверяем, попадает ли день рождения в диапазон
                if (birthday_date - today).days <= days:
                    upcoming_birthdays.append(birthday)
            except ValueError:
                # Если дата некорректна (например, 29 февраля в невисокосный год), пропускаем
                continue
        
        return upcoming_birthdays