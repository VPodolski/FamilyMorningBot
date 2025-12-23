import logging
import aiohttp
from typing import Optional, List, Dict
from datetime import date
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings

logger = logging.getLogger(__name__)


class HolidayProviderInterface:
    """Интерфейс для провайдера праздников"""
    
    async def get_holidays(self, date: date, locale: str = "ru") -> Optional[List[str]]:
        """
        Получить праздники на указанную дату
        """
        raise NotImplementedError


class PublicHolidayAPIProvider(HolidayProviderInterface):
    """Провайдер праздников через публичное API"""
    
    def __init__(self):
        self.base_url = "https://date.nager.at/api/v3/publicholidays"
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def get_holidays(self, date_obj: date, locale: str = "RU") -> Optional[List[str]]:
        """
        Получить праздники через публичное API
        """
        try:
            # API использует формат YYYY/MM/DD
            year = date_obj.year
            country_code = locale if len(locale) == 2 else "RU"  # по умолчанию Россия
            
            url = f"{self.base_url}/{year}/{country_code}"
            timeout = aiohttp.ClientTimeout(total=10)  # 10 секунд таймаут
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=timeout) as response:
                    if response.status == 200:
                        holidays_data = await response.json()
                        
                        # Находим праздники, которые приходятся на указанную дату
                        target_date_str = date_obj.strftime("%Y-%m-%d")
                        holidays = []
                        
                        for holiday in holidays_data:
                            if holiday["date"] == target_date_str:
                                holidays.append(holiday["name"])
                        
                        return holidays if holidays else None
                    elif response.status == 404:
                        logger.warning(f"Праздники не найдены для {date_obj} в стране {country_code}")
                        return None
                    else:
                        logger.error(f"Ошибка при получении праздников: {response.status}")
                        # Вызываем исключение для повторной попытки
                        raise aiohttp.ClientResponseError(
                            request_info=response.request_info,
                            history=response.history,
                            status=response.status,
                            message=f"Ошибка при получении праздников: {response.status}"
                        )
        except asyncio.TimeoutError:
            logger.error("Таймаут при запросе к API праздников")
            raise
        except Exception as e:
            logger.error(f"Исключение при получении праздников: {e}")
            # Вызываем исключение для повторной попытки
            raise


class LocalHolidayProvider(HolidayProviderInterface):
    """Локальный провайдер праздников (заглушка)"""
    
    def __init__(self):
        # Локальный словарь праздников
        self.holidays = {
            "01-01": ["Новый год"],
            "02-01": ["Новогодние каникулы"],
            "03-01": ["Новогодние каникулы"],
            "04-01": ["Новогодние каникулы"],
            "05-01": ["Новогодние каникулы"],
            "06-01": ["Новогодние каникулы"],
            "07-01": ["Рождество Христово"],
            "08-01": ["Новогодние каникулы"],
            "23-02": ["День защитника Отечества"],
            "08-03": ["Международный женский день"],
            "01-05": ["Праздник Весны и Труда"],
            "09-05": ["День Победы"],
            "12-06": ["День России"],
            "04-11": ["День народного единства"]
        }
    
    async def get_holidays(self, date_obj: date, locale: str = "ru") -> Optional[List[str]]:
        """
        Получить праздники из локального словаря
        """
        try:
            date_key = date_obj.strftime("%d-%m")
            return self.holidays.get(date_key, None)
        except Exception as e:
            logger.error(f"Исключение при получении праздников из локального словаря: {e}")
            return None


class HolidayService:
    """
    Сервис для получения информации о праздниках
    Позволяет использовать разные провайдеры с единым интерфейсом
    """
    
    def __init__(self, provider: Optional[HolidayProviderInterface] = None):
        # По умолчанию используем публичный API, с fallback на локальный провайдер
        self.provider = provider or PublicHolidayAPIProvider()
        self.fallback_provider = LocalHolidayProvider()
    
    async def get_today_holidays(self, locale: str = "RU") -> Optional[List[str]]:
        """
        Получить праздники на сегодня
        """
        today = date.today()
        return await self.get_holidays(today, locale)
    
    async def get_holidays(self, date_obj: date, locale: str = "RU") -> Optional[List[str]]:
        """
        Получить праздники на указанную дату
        Сначала пробуем получить из основного провайдера, при ошибке - используем fallback
        """
        try:
            holidays = await self.provider.get_holidays(date_obj, locale)
            if holidays is None:
                # Если основной провайдер не вернул праздников, пробуем fallback
                holidays = await self.fallback_provider.get_holidays(date_obj, locale)
            return holidays
        except Exception as e:
            logger.error(f"Ошибка при получении праздников, используем fallback: {e}")
            # В случае ошибки используем fallback провайдер
            return await self.fallback_provider.get_holidays(date_obj, locale)