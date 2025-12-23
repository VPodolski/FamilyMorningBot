from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository import FamilyMemberRepository
from app.models import FamilyMember


class FamilyService:
    def __init__(self):
        self.family_repo = FamilyMemberRepository()

    async def add_family_member(
        self, 
        session: AsyncSession, 
        chat_id: str, 
        name: str, 
        role: str, 
        telegram_user_id: Optional[str] = None
    ) -> FamilyMember:
        """Добавить члена семьи"""
        return await self.family_repo.create(session, chat_id, name, role, telegram_user_id)

    async def get_family_members(self, session: AsyncSession, chat_id: str) -> List[FamilyMember]:
        """Получить всех членов семьи для чата"""
        return await self.family_repo.get_by_chat_id(session, chat_id)

    async def get_family_member(self, session: AsyncSession, member_id: int) -> Optional[FamilyMember]:
        """Получить члена семьи по ID"""
        return await self.family_repo.get_by_id(session, member_id)

    async def remove_family_member(self, session: AsyncSession, member_id: int) -> bool:
        """Удалить члена семьи"""
        return await self.family_repo.delete(session, member_id)