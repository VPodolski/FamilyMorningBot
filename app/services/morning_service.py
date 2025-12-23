from typing import List, Optional, Dict
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Chat, Birthday, Task, MenuItem
from app.services import WeatherService, HolidayService, JokeService
from app.services.birthday_service import BirthdayService
from app.services.task_service import TaskService
from app.services.menu_service import MenuService
from app.utils.formatter import format_morning_digest


class MorningService:
    def __init__(self):
        self.weather_service = WeatherService()
        self.holiday_service = HolidayService()
        self.joke_service = JokeService()
        self.birthday_service = BirthdayService()
        self.task_service = TaskService()
        self.menu_service = MenuService()

    async def build_morning_digest(self, session: AsyncSession, chat: Chat) -> str:
        """Построить утренний дайджест для чата"""
        # Получаем дату и время для чата с учетом его временной зоны
        # Для упрощения используем локальное время, в реальном приложении нужно учитывать timezone
        
        today = datetime.now()
        
        # Получаем погоду
        weather = await self.weather_service.get_weather(chat.title)  # Используем название чата как город
        
        # Получаем праздник
        holidays = await self.holiday_service.get_today_holidays()
        holiday = holidays[0] if holidays else None
        
        # Получаем дни рождения
        upcoming_birthdays = await self.birthday_service.get_upcoming_birthdays(session, chat.chat_id, days=7)
        birthdays = []
        for bd in upcoming_birthdays:
            age = None
            if bd.year:
                age = today.year - bd.year
            birthdays.append({
                'name': bd.member_name,
                'date': f"{bd.day}.{bd.month}",
                'age': age
            })
        
        # Получаем задачи на сегодня
        today_tasks = await self.task_service.get_today_tasks(session, chat.chat_id, today)
        tasks = []
        for task in today_tasks:
            tasks.append({
                'time': task.dt_start.time(),
                'description': task.title
            })
        
        # Получаем меню на сегодня
        today_menu = await self.menu_service.get_menu_items_by_date(session, chat.chat_id, today)
        menu = []
        for item in today_menu:
            # Здесь нужно получить информацию о блюде по dish_id
            # В реальном приложении нужно добавить метод для получения блюда по ID
            menu.append({
                'emoji': '🍽',  # Заглушка, в реальном приложении будет зависеть от типа приема пищи
                'type': 'Блюдо',  # Заглушка
                'dish': f'Блюдо ID: {item.dish_id}'  # Заглушка
            })
        
        # Получаем анекдот
        joke = self.joke_service.get_random_joke()
        
        # Форматируем дайджест
        return format_morning_digest(today, holiday, weather, birthdays, tasks, menu, joke)