from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from .base import Base


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    chat_id: Mapped[str] = mapped_column(String, ForeignKey("chats.chat_id"), index=True)  # Ссылка на чат
    title: Mapped[str] = mapped_column(String)  # Заголовок задачи
    description: Mapped[str] = mapped_column(String, nullable=True) # Описание задачи
    dt_start: Mapped[datetime] = mapped_column(DateTime)  # Дата и время начала задачи
    dt_end: Mapped[datetime] = mapped_column(DateTime, nullable=True)  # Дата и время окончания задачи
    all_day: Mapped[bool] = mapped_column(Boolean, default=False)  # Флаг "весь день"
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Task(id={self.id}, title={self.title}, dt_start={self.dt_start}, all_day={self.all_day})>"