from typing import List, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository import MenuItemRepository
from app.models import MenuItem


class MenuService:
    def __init__(self):
        self.menu_repo = MenuItemRepository()

    async def add_menu_item(
        self, 
        session: AsyncSession, 
        chat_id: str, 
        dish_id: int, 
        date: datetime
    ) -> MenuItem:
        """Добавить элемент меню"""
        return await self.menu_repo.create(session, chat_id, dish_id, date)

    async def get_menu_items(self, session: AsyncSession, chat_id: str) -> List[MenuItem]:
        """Получить все элементы меню для чата"""
        return await self.menu_repo.get_by_chat_id(session, chat_id)

    async def get_menu_items_by_date(self, session: AsyncSession, chat_id: str, date: datetime) -> List[MenuItem]:
        """Получить элементы меню для чата на определенную дату"""
        return await self.menu_repo.get_by_date(session, chat_id, date)

    async def get_menu_item(self, session: AsyncSession, menu_item_id: int) -> Optional[MenuItem]:
        """Получить элемент меню по ID"""
        return await self.menu_repo.get_by_id(session, menu_item_id)

    async def remove_menu_item(self, session: AsyncSession, menu_item_id: int) -> bool:
        """Удалить элемент меню"""
        return await self.menu_repo.delete(session, menu_item_id)