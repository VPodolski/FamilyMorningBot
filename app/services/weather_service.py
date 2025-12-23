import logging
import aiohttp
from typing import Optional, Dict, Union
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings

logger = logging.getLogger(__name__)


class WeatherService:
    """
    Сервис для получения погоды через OpenWeatherMap API
    """
    
    def __init__(self):
        self.api_key = settings.weather_api_key.get_secret_value()
        self.base_url = "http://api.openweathermap.org/data/2.5/weather"
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def get_weather(self, city: Optional[str] = None, lat: Optional[float] = None, lon: Optional[float] = None) -> Optional[Dict[str, Union[str, float]]]:
        """
        Получить погоду для указанного города или координат
        """
        try:
            params = {
                'appid': self.api_key,
                'units': 'metric',  # Для получения температуры в Цельсиях
                'lang': 'ru'  # Для получения описания погоды на русском языке
            }
            
            # Определяем параметры запроса в зависимости от входных данных
            if city:
                params['q'] = city
            elif lat is not None and lon is not None:
                params['lat'] = lat
                params['lon'] = lon
            else:
                logger.error("Необходимо указать либо город, либо координаты")
                return None
            
            timeout = aiohttp.ClientTimeout(total=10)  # 10 секунд таймаут
            async with self.session.get(self.base_url, params=params, timeout=timeout) as response:
                if response.status == 200:
                    data = await response.json()
                    return {
                        'temperature': round(data['main']['temp']),
                        'feels_like': round(data['main']['feels_like']),
                        'description': data['weather'][0]['description'],
                        'humidity': data['main']['humidity'],
                        'wind_speed': data['wind']['speed'],
                        'city': data['name'],
                        'country': data['sys']['country'],
                        'rain_1h': data.get('rain', {}).get('1h', 0) if 'rain' in data else 0
                    }
                elif response.status == 404:
                    logger.warning(f"Город не найден: {city or f'{lat}, {lon}'}")
                    return None
                else:
                    logger.error(f"Ошибка при получении погоды: {response.status}, {await response.text()}")
                    # Вызываем исключение для повторной попытки
                    raise aiohttp.ClientResponseError(
                        request_info=response.request_info,
                        history=response.history,
                        status=response.status,
                        message=f"Ошибка при получении погоды: {response.status}"
                    )
        except asyncio.TimeoutError:
            logger.error("Таймаут при запросе к API погоды")
            raise
        except Exception as e:
            logger.error(f"Исключение при получении погоды: {e}")
            # Вызываем исключение для повторной попытки
            raise


# Использование:
# async with WeatherService() as ws:
#     weather = await ws.get_weather(city="Moscow")
#     print(weather)