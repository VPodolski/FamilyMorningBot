from pydantic_settings import BaseSettings
from pydantic import SecretStr


class Settings(BaseSettings):
    bot_token: SecretStr
    database_url: str = "sqlite+aiosqlite:///./family_morning_bot.db"
    weather_api_key: SecretStr
    timezone: str = "Europe/Moscow"
    default_city: str = "Moscow"
    morning_time_hour: int = 8
    morning_time_minute: int = 0
    
    class Config:
        env_file = ".env"


settings = Settings()