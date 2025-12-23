from datetime import datetime
from typing import List, Optional


def format_date(date: datetime) -> str:
    """Форматирование даты в формат ДД.ММ.ГГГ"""
    return date.strftime("%d.%m.%Y")


def format_datetime(date: datetime) -> str:
    """Форматирование даты и времени в формат ДД.ММ.ГГГГ ЧЧ:М"""
    return date.strftime("%d.%m.%Y %H:%M")


def format_time(time: datetime.time) -> str:
    """Форматирование времени в формат ЧЧ:ММ"""
    return time.strftime("%H:%M")


def format_birthday_date(date: datetime) -> str:
    """Форматирование даты рождения в формат ДД.ММ"""
    return date.strftime("%d.%m")


def format_morning_digest(
    date: datetime,
    holiday: Optional[str],
    weather: Optional[dict],
    birthdays: List[dict],
    tasks: List[dict],
    menu: List[dict],
    joke: Optional[str]
) -> str:
    """
    Форматирование утреннего дайджеста
    """
    digest = f"🌅 Доброе утро, семья! 🌅\n{format_date(date)}\n\n"
    
    digest += "📅 Сегодня:\n"
    
    if holiday:
        digest += f"• Праздник: {holiday}\n"
    
    if weather:
        digest += f"• Погода: {weather['temperature']}°C, {weather['description']}\n"
    
    if birthdays:
        digest += "• Дни рождения: \n"
        for birthday in birthdays:
            digest += f"  🎂 {birthday['name']} ({birthday['date']}"
            if 'age' in birthday:
                digest += f", возраст: {birthday['age']}"
            digest += ")\n"
    
    if tasks:
        digest += "• Задачи на сегодня:\n"
        for task in tasks:
            digest += f"  ⏰ {format_time(task['time'])} - {task['description']}\n"
    
    if menu:
        digest += "• Меню на сегодня:\n"
        for meal in menu:
            digest += f"  {meal['emoji']} {meal['type']}: {meal['dish']}\n"
    
    if joke:
        digest += f"• Шутка дня: {joke} 😄\n"
    
    return digest