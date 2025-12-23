from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository import DishRepository
from app.models import Dish


class DishService:
    def __init__(self):
        self.dish_repo = DishRepository()

    async def add_dish(
        self, 
        session: AsyncSession, 
        chat_id: str, 
        name: str, 
        notes: Optional[str] = None
    ) -> Dish:
        """Добавить блюдо"""
        return await self.dish_repo.create(session, chat_id, name, notes)

    async def get_dishes(self, session: AsyncSession, chat_id: str) -> List[Dish]:
        """Получить все блюда для чата"""
        return await self.dish_repo.get_by_chat_id(session, chat_id)

    async def get_dish(self, session: AsyncSession, dish_id: int) -> Optional[Dish]:
        """Получить блюдо по ID"""
        return await self.dish_repo.get_by_id(session, dish_id)

    async def remove_dish(self, session: AsyncSession, dish_id: int) -> bool:
        """Удалить блюдо"""
        return await self.dish_repo.delete(session, dish_id)