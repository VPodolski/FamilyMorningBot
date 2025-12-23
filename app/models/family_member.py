from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from .base import Base


class FamilyMember(Base):
    __tablename__ = "family_members"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    chat_id: Mapped[str] = mapped_column(String, ForeignKey("chats.chat_id"), index=True)  # Ссылка на чат
    name: Mapped[str] = mapped_column(String, index=True)  # Имя члена семьи
    role: Mapped[str] = mapped_column(String)  # Роль/пояснение
    telegram_user_id: Mapped[str] = mapped_column(String, nullable=True)  # Telegram ID (опционально)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<FamilyMember(id={self.id}, name={self.name}, role={self.role})>"