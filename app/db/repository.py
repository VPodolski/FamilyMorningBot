from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, and_

from app.models import Chat, FamilyMember, Birthday, Task, Dish, MenuItem


class BaseRepository(ABC):
    @property
    @abstractmethod
    def model(self):
        pass


class ChatRepository(BaseRepository):
    model = Chat

    async def create(self, session: AsyncSession, chat_id: str, title: str, timezone: str = "Europe/Moscow") -> Chat:
        chat = Chat(chat_id=chat_id, title=title, timezone=timezone)
        session.add(chat)
        await session.commit()
        await session.refresh(chat)
        return chat

    async def get_by_id(self, session: AsyncSession, chat_id: str) -> Optional[Chat]:
        result = await session.execute(select(Chat).where(Chat.chat_id == chat_id))
        return result.scalar_one_or_none()

    async def update_timezone(self, session: AsyncSession, chat_id: str, timezone: str) -> Optional[Chat]:
        chat = await self.get_by_id(session, chat_id)
        if chat:
            chat.timezone = timezone
            await session.commit()
            await session.refresh(chat)
        return chat


class FamilyMemberRepository(BaseRepository):
    model = FamilyMember

    async def create(self, session: AsyncSession, chat_id: str, name: str, role: str, telegram_user_id: Optional[str] = None) -> FamilyMember:
        member = FamilyMember(chat_id=chat_id, name=name, role=role, telegram_user_id=telegram_user_id)
        session.add(member)
        await session.commit()
        await session.refresh(member)
        return member

    async def get_by_chat_id(self, session: AsyncSession, chat_id: str) -> List[FamilyMember]:
        result = await session.execute(select(FamilyMember).where(FamilyMember.chat_id == chat_id))
        return result.scalars().all()

    async def get_by_id(self, session: AsyncSession, member_id: int) -> Optional[FamilyMember]:
        result = await session.execute(select(FamilyMember).where(FamilyMember.id == member_id))
        return result.scalar_one_or_none()

    async def delete(self, session: AsyncSession, member_id: int) -> bool:
        result = await session.execute(delete(FamilyMember).where(FamilyMember.id == member_id))
        await session.commit()
        return result.rowcount > 0


class BirthdayRepository(BaseRepository):
    model = Birthday

    async def create(self, session: AsyncSession, chat_id: str, member_name: str, day: int, month: int, year: Optional[int] = None) -> Birthday:
        birthday = Birthday(chat_id=chat_id, member_name=member_name, day=day, month=month, year=year)
        session.add(birthday)
        await session.commit()
        await session.refresh(birthday)
        return birthday

    async def get_by_chat_id(self, session: AsyncSession, chat_id: str) -> List[Birthday]:
        result = await session.execute(select(Birthday).where(Birthday.chat_id == chat_id))
        return result.scalars().all()

    async def get_by_id(self, session: AsyncSession, birthday_id: int) -> Optional[Birthday]:
        result = await session.execute(select(Birthday).where(Birthday.id == birthday_id))
        return result.scalar_one_or_none()

    async def delete(self, session: AsyncSession, birthday_id: int) -> bool:
        result = await session.execute(delete(Birthday).where(Birthday.id == birthday_id))
        await session.commit()
        return result.rowcount > 0


class TaskRepository(BaseRepository):
    model = Task

    async def create(
        self, 
        session: AsyncSession, 
        chat_id: str, 
        title: str, 
        description: Optional[str] = None,
        dt_start: datetime = None,
        dt_end: Optional[datetime] = None,
        all_day: bool = False
    ) -> Task:
        task = Task(
            chat_id=chat_id, 
            title=title, 
            description=description, 
            dt_start=dt_start, 
            dt_end=dt_end, 
            all_day=all_day
        )
        session.add(task)
        await session.commit()
        await session.refresh(task)
        return task

    async def get_by_chat_id(self, session: AsyncSession, chat_id: str) -> List[Task]:
        result = await session.execute(select(Task).where(Task.chat_id == chat_id))
        return result.scalars().all()

    async def get_by_id(self, session: AsyncSession, task_id: int) -> Optional[Task]:
        result = await session.execute(select(Task).where(Task.id == task_id))
        return result.scalar_one_or_none()

    async def get_today_tasks(self, session: AsyncSession, chat_id: str, today: datetime) -> List[Task]:
        # Получаем задачи на конкретный день
        start_of_day = today.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = today.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        result = await session.execute(
            select(Task).where(
                and_(
                    Task.chat_id == chat_id,
                    Task.dt_start >= start_of_day,
                    Task.dt_start <= end_of_day
                )
            ).order_by(Task.dt_start)
        )
        return result.scalars().all()

    async def delete(self, session: AsyncSession, task_id: int) -> bool:
        result = await session.execute(delete(Task).where(Task.id == task_id))
        await session.commit()
        return result.rowcount > 0


class DishRepository(BaseRepository):
    model = Dish

    async def create(self, session: AsyncSession, chat_id: str, name: str, notes: Optional[str] = None) -> Dish:
        dish = Dish(chat_id=chat_id, name=name, notes=notes)
        session.add(dish)
        await session.commit()
        await session.refresh(dish)
        return dish

    async def get_by_chat_id(self, session: AsyncSession, chat_id: str) -> List[Dish]:
        result = await session.execute(select(Dish).where(Dish.chat_id == chat_id))
        return result.scalars().all()

    async def get_by_id(self, session: AsyncSession, dish_id: int) -> Optional[Dish]:
        result = await session.execute(select(Dish).where(Dish.id == dish_id))
        return result.scalar_one_or_none()

    async def delete(self, session: AsyncSession, dish_id: int) -> bool:
        result = await session.execute(delete(Dish).where(Dish.id == dish_id))
        await session.commit()
        return result.rowcount > 0


class MenuItemRepository(BaseRepository):
    model = MenuItem

    async def create(self, session: AsyncSession, chat_id: str, dish_id: int, date: datetime) -> MenuItem:
        menu_item = MenuItem(chat_id=chat_id, dish_id=dish_id, date=date)
        session.add(menu_item)
        await session.commit()
        await session.refresh(menu_item)
        return menu_item

    async def get_by_chat_id(self, session: AsyncSession, chat_id: str) -> List[MenuItem]:
        result = await session.execute(select(MenuItem).where(MenuItem.chat_id == chat_id))
        return result.scalars().all()

    async def get_by_date(self, session: AsyncSession, chat_id: str, date: datetime) -> List[MenuItem]:
        result = await session.execute(
            select(MenuItem).where(
                and_(
                    MenuItem.chat_id == chat_id,
                    MenuItem.date == date.date()
                )
            )
        )
        return result.scalars().all()

    async def get_by_id(self, session: AsyncSession, menu_item_id: int) -> Optional[MenuItem]:
        result = await session.execute(select(MenuItem).where(MenuItem.id == menu_item_id))
        return result.scalar_one_or_none()

    async def delete(self, session: AsyncSession, menu_item_id: int) -> bool:
        result = await session.execute(delete(MenuItem).where(MenuItem.id == menu_item_id))
        await session.commit()
        return result.rowcount > 0