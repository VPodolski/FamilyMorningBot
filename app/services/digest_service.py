from datetime import datetime, date
from typing import Dict, List, Optional
import html
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Chat, Birthday, Task, MenuItem
from app.services import WeatherService, HolidayService, JokeService
from app.services.birthday_service import BirthdayService
from app.services.task_service import TaskService
from app.services.menu_service import MenuService
from app.services.dish_service import DishService


class DigestService:
    def __init__(self):
        self.weather_service = WeatherService()
        self.holiday_service = HolidayService()
        self.joke_service = JokeService()
        self.birthday_service = BirthdayService()
        self.task_service = TaskService()
        self.menu_service = MenuService()
        self.dish_service = DishService()

    async def build_morning_digest(self, session: AsyncSession, chat: Chat) -> str:
        """Построить утренний дайджест для чата"""
        # Получаем дату и день недели
        today = datetime.now()
        weekday = self._get_weekday_name(today.weekday())
        
        # Экранируем название чата для HTML
        chat_title = html.escape(chat.title)
        
        # Начинаем формировать сообщение
        digest_parts = [
            f"🌅 <b>Доброе утро, {chat_title}!</b> 🌅",
            f"<b>{today.strftime('%d.%m.%Y')}</b>, {weekday}"
        ]
        
        # Получаем праздник
        holidays = await self.holiday_service.get_today_holidays("RU")
        if holidays:
            holiday_text = html.escape(holidays[0])  # Берем первый праздник
            digest_parts.append(f"\n<b>🎉 Праздник:</b> {holiday_text}")
        
        # Получаем погоду
        async with self.weather_service as ws:
            weather = await ws.get_weather(city=chat.title)  # Используем название чата как город
        if weather:
            weather_text = (
                f"<b>🌡 Погода:</b> {weather['temperature']}°C, ощущается как {weather['feels_like']}°C\n"
                f"️<b>📝 Описание:</b> {html.escape(weather['description'])}\n"
                f"<b>💨 Ветер:</b> {weather['wind_speed']} м/с"
            )
            if weather['rain_1h'] > 0:
                weather_text += f", 🌧 Осадки: {weather['rain_1h']} мм за последний час"
            digest_parts.append(weather_text)
        
        # Получаем дни рождения
        upcoming_birthdays = await self.birthday_service.get_upcoming_birthdays(session, chat.chat_id, days=7)
        if upcoming_birthdays:
            birthday_parts = ["<b>🎂 Дни рождения:</b>"]
            today_birthdays = [bd for bd in upcoming_birthdays if bd.day == today.day and bd.month == today.month]
            other_birthdays = [bd for bd in upcoming_birthdays if not (bd.day == today.day and bd.month == today.month)]
            
            # Дни рождения сегодня
            if today_birthdays:
                for bd in today_birthdays:
                    age_text = f", возраст: {today.year - bd.year}" if bd.year else ""
                    birthday_parts.append(f"• <b>Сегодня:</b> {html.escape(bd.member_name)}{age_text}")
            
            # Другие ближайшие дни рождения
            if other_birthdays:
                other_birthdays.sort(key=lambda x: (x.month, x.day))  # Сортировка по дате
                for bd in other_birthdays:
                    age_text = f", возраст: {today.year - bd.year}" if bd.year else ""
                    bd_date = date(today.year, bd.month, bd.day).strftime('%d.%m')
                    birthday_parts.append(f"• <b>{bd_date}:</b> {html.escape(bd.member_name)}{age_text}")
            
            digest_parts.append("\n".join(birthday_parts))
        
        # Получаем задачи на сегодня
        today_tasks = await self.task_service.get_today_tasks(session, chat.chat_id, today)
        if today_tasks:
            task_parts = ["<b>📝 Задачи на сегодня:</b>"]
            # Сортировка задач по времени
            sorted_tasks = sorted(today_tasks, key=lambda x: x.dt_start.time())
            for task in sorted_tasks:
                time_str = task.dt_start.strftime('%H:%M')
                if task.all_day:
                    time_str = "весь день"
                task_parts.append(f"• <b>{time_str}:</b> {html.escape(task.title)}")
            digest_parts.append("\n".join(task_parts))
        
        # Получаем меню на сегодня
        today_menu = await self.menu_service.get_menu_items_by_date(session, chat.chat_id, today)
        if today_menu:
            menu_parts = ["<b>🍽 Меню на сегодня:</b>"]
            for menu_item in today_menu:
                # Получаем информацию о блюде
                dish = await self.dish_service.get_dish(session, menu_item.dish_id)
                if dish:
                    dish_name = html.escape(dish.name)
                    menu_parts.append(f"• {dish_name}")
            digest_parts.append("\n".join(menu_parts))
        
        # Получаем анекдот
        joke = await self.joke_service.get_random_joke()
        if joke:
            joke_text = html.escape(joke)
            digest_parts.append(f"\n<b>😄 Шутка дня:</b> {joke_text}")
        
        return "\n\n".join(digest_parts)

    def _get_weekday_name(self, weekday: int) -> str:
        """Получить название дня недели на русском языке"""
        weekdays = [
            "понедельник",
            "вторник", 
            "среда",
            "четверг",
            "пятница",
            "суббота",
            "воскресенье"
        ]
        return weekdays[weekday].capitalize()


# Пример итогового сообщения:
"""
🌅 <b>Доброе утро, Семья Ивановых!</b> 🌅
<b>25.12.2023</b>, Воскресенье

<b>🎉 Праздник:</b> День святого Николая

<b>🌡 Погода:</b> -2°C, ощущается как -5°C
️<b>📝 Описание:</b> Небольшой снег
<b>💨 Ветер:</b> 3.5 м/с

<b>🎂 Дни рождения:</b>
• <b>Сегодня:</b> Мама, возраст: 45
• <b>28.12:</b> Дедушка, возраст: 72

<b>📝 Задачи на сегодня:</b>
• <b>10:00:</b> Встреча с врачом
• <b>весь день:</b> Подготовка к Новому году

<b>🍽 Меню на сегодня:</b>
• Овсянка с ягодами
• Борщ
• Курица с овощами

<b>😄 Шутка дня:</b> Почему программисты не любят природу? Потому что в ней слишком много багов!
"""