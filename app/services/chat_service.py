from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository import ChatRepository
from app.models import Chat


class ChatService:
    def __init__(self):
        self.chat_repo = ChatRepository()

    async def get_or_create_chat(self, session: AsyncSession, chat_id: str, title: str) -> Chat:
        """Получить чат по ID или создать новый"""
        chat = await self.chat_repo.get_by_id(session, chat_id)
        if not chat:
            chat = await self.chat_repo.create(session, chat_id, title)
        return chat

    async def update_timezone(self, session: AsyncSession, chat_id: str, timezone: str) -> Optional[Chat]:
        """Обновить временную зону для чата"""
        return await self.chat_repo.update_timezone(session, chat_id, timezone)