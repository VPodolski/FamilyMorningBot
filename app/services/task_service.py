from typing import List, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository import TaskRepository
from app.models import Task


class TaskService:
    def __init__(self):
        self.task_repo = TaskRepository()

    async def add_task(
        self, 
        session: AsyncSession, 
        chat_id: str, 
        title: str, 
        description: Optional[str] = None,
        dt_start: datetime = None,
        dt_end: Optional[datetime] = None,
        all_day: bool = False
    ) -> Task:
        """Добавить задачу"""
        return await self.task_repo.create(session, chat_id, title, description, dt_start, dt_end, all_day)

    async def get_tasks(self, session: AsyncSession, chat_id: str) -> List[Task]:
        """Получить все задачи для чата"""
        return await self.task_repo.get_by_chat_id(session, chat_id)

    async def get_task(self, session: AsyncSession, task_id: int) -> Optional[Task]:
        """Получить задачу по ID"""
        return await self.task_repo.get_by_id(session, task_id)

    async def get_today_tasks(self, session: AsyncSession, chat_id: str, today: datetime) -> List[Task]:
        """Получить задачи на сегодня"""
        return await self.task_repo.get_today_tasks(session, chat_id, today)

    async def remove_task(self, session: AsyncSession, task_id: int) -> bool:
        """Удалить задачу"""
        return await self.task_repo.delete(session, task_id)