from sqlalchemy import Column, Integer, String, DateTime, Time
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime, time
from .base import Base


class Chat(Base):
    __tablename__ = "chats"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    chat_id: Mapped[str] = mapped_column(String, unique=True, index=True)  # Telegram chat ID
    title: Mapped[str] = mapped_column(String)
    timezone: Mapped[str] = mapped_column(String, default="Europe/Moscow")
    morning_time: Mapped[time] = mapped_column(Time, default=time(8, 30))  # Время утреннего дайджеста (по умолчанию 08:30)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Chat(id={self.id}, chat_id={self.chat_id}, title={self.title})>"