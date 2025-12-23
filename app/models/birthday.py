from sqlalchemy import Column, Integer, String, DateTime, Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from .base import Base


class Birthday(Base):
    __tablename__ = "birthdays"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    chat_id: Mapped[str] = mapped_column(String, ForeignKey("chats.chat_id"), index=True)  # Ссылка на чат
    member_name: Mapped[str] = mapped_column(String, index=True)  # Имя члена семьи
    day: Mapped[int] = mapped_column(Integer)  # День рождения
    month: Mapped[int] = mapped_column(Integer)  # Месяц рождения
    year: Mapped[int] = mapped_column(Integer, nullable=True)  # Год рождения (опционально)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Birthday(id={self.id}, member_name={self.member_name}, date={self.day}.{self.month}.{self.year or 'XXXX'})>"