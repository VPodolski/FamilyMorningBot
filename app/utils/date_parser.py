from datetime import datetime
from typing import Optional
import re


def parse_date(date_str: str) -> Optional[datetime]:
    """
    Парсинг даты из строкового формата
    Поддерживаемые форматы:
    - ДД.М.ГГГГ (например, 25.12.2023)
    - ДД.ММ (например, 25.12)
    """
    # Паттерн для ДД.ММ.ГГГГ
    pattern_full = r'^(\d{1,2})\.(\d{1,2})\.(\d{4})$'
    # Паттерн для ДД.ММ
    pattern_short = r'^(\d{1,2})\.(\d{1,2})$'
    
    match_full = re.match(pattern_full, date_str)
    if match_full:
        day, month, year = map(int, match_full.groups())
        try:
            return datetime(year, month, day)
        except ValueError:
            return None
    
    match_short = re.match(pattern_short, date_str)
    if match_short:
        day, month = map(int, match_short.groups())
        current_year = datetime.now().year
        try:
            # Возвращаем дату с текущим годом для краткого формата
            return datetime(current_year, month, day)
        except ValueError:
            return None
    
    return None


def parse_time(time_str: str) -> Optional[datetime.time]:
    """
    Парсинг времени из строкового формата
    Поддерживаемый формат: ЧЧ:ММ или Ч:ММ (например, 8:00 или 08:00)
    """
    pattern = r'^(\d{1,2}):(\d{2})$'
    match = re.match(pattern, time_str)
    
    if match:
        hour, minute = map(int, match.groups())
        if 0 <= hour <= 23 and 0 <= minute <= 59:
            return datetime.time(hour, minute)
    
    return None