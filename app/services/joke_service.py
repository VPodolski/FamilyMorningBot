import logging
import random
import asyncio
from typing import Optional
from tenacity import retry, stop_after_attempt, wait_exponential

import aiohttp

logger = logging.getLogger(__name__)


class JokeProviderInterface:
    """Интерфейс для провайдера анекдотов"""
    
    async def get_joke(self) -> Optional[str]:
        """
        Получить анекдот
        """
        raise NotImplementedError


class PublicJokeAPIProvider(JokeProviderInterface):
    """Провайдер анекдотов через публичное API"""
    
    def __init__(self):
        self.urls = [
            "https://official-joke-api.appspot.com/random_joke",  # API для случайной шутки
            "https://v2.jokeapi.dev/joke/Any?blacklistFlags=nsfw,religious,political,racist,sexist,explicit&type=single"  # JokeAPI
        ]
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def get_joke(self) -> Optional[str]:
        """
        Получить анекдот через публичное API
        """
        try:
            # Пробуем разные API по очереди
            for url in self.urls:
                try:
                    timeout = aiohttp.ClientTimeout(total=10)  # 10 секунд таймаут
                    async with aiohttp.ClientSession() as session:
                        async with session.get(url, timeout=timeout) as response:
                            if response.status == 200:
                                data = await response.json()
                                
                                # Обработка ответа от разных API
                                if "setup" in data and "punchline" in data:
                                    # Формат: setup - punchline
                                    return f"{data['setup']} {data['punchline']}"
                                elif "joke" in data:
                                    # Прямой формат шутки
                                    return data["joke"]
                                else:
                                    # Если формат неизвестен, пробуем следующий API
                                    continue
                except Exception as e:
                    logger.warning(f"Ошибка при запросе к {url}: {e}")
                    continue  # Пробуем следующий URL
            
            # Если все API не сработали
            logger.warning("Не удалось получить анекдот из публичных API")
            return None
        except asyncio.TimeoutError:
            logger.error("Таймаут при запросе к API анекдотов")
            raise
        except Exception as e:
            logger.error(f"Исключение при получении анекдота: {e}")
            # Вызываем исключение для повторной попытки
            raise


class LocalJokeProvider(JokeProviderInterface):
    """Локальный провайдер анекдотов (заглушка)"""
    
    def __init__(self):
        # Локальный список анекдотов
        self.jokes = [
            "Блокнот - это устройство для хранения ненужной информации, чтобы не забыть.",
            "Если вы нашли копеечку, это значит, что где-то валяется еще полкопейки.",
            "Программисты не умирают, они теряют память.",
            "Почему программисты всегда путают Хэлоуин и Рождество? Потому что Oct 31 = Dec 25.",
            "Если бы программисты были врачами, они бы говорили: «У вас проблемы с сердцем? Попробуйте перезагрузить».",
            "Компьютер - устройство, которое может заменить человека. Но только один человек может заменить компьютер.",
            "Если бы программисты были строителями, то первый человек, залезший на дерево, умер бы от голоду.",
            "Без багов не может быть хорошей программы. Их надо добавлять специально.",
            "Если у тебя есть клавиатура, приходи. Если клавиатуры нет, их можно купить.",
            "Если вы не знаете, что такое рекурсия, то вы не знаете, что такое рекурсия."
        ]
    
    async def get_joke(self) -> Optional[str]:
        """
        Получить случайный анекдот из локального списка
        """
        try:
            return random.choice(self.jokes)
        except Exception as e:
            logger.error(f"Исключение при получении анекдота из локального списка: {e}")
            return None


class JokeService:
    """
    Сервис для получения анекдотов
    Позволяет использовать разные провайдеры с единым интерфейсом
    """
    
    def __init__(self, provider: Optional[JokeProviderInterface] = None):
        # По умолчанию используем публичный API, с fallback на локальный провайдер
        self.provider = provider or PublicJokeAPIProvider()
        self.fallback_provider = LocalJokeProvider()
    
    async def get_random_joke(self) -> Optional[str]:
        """
        Получить случайный анекдот
        Сначала пробуем получить из основного провайдера, при ошибке - используем fallback
        """
        try:
            joke = await self.provider.get_joke()
            if joke is None:
                # Если основной провайдер не вернул анекдот, пробуем fallback
                joke = await self.fallback_provider.get_joke()
            return joke
        except Exception as e:
            logger.error(f"Ошибка при получении анекдота, используем fallback: {e}")
            # В случае ошибки используем fallback провайдер
            return await self.fallback_provider.get_joke()