from sqlalchemy import Column, Integer, Date, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from .base import Base


class MenuItem(Base):
    __tablename__ = "menu_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    chat_id: Mapped[str] = mapped_column(String, ForeignKey("chats.chat_id"), index=True)  # Ссылка на чат
    dish_id: Mapped[int] = mapped_column(Integer, ForeignKey("dishes.id"), index=True)  # Ссылка на блюдо
    date: Mapped[datetime] = mapped_column(Date)  # Дата, на которую запланировано блюдо
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<MenuItem(id={self.id}, dish_id={self.dish_id}, date={self.date})>"