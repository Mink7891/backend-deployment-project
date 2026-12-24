import os
from urllib.parse import quote

from dotenv import load_dotenv

load_dotenv()


class Settings:
    def __init__(self) -> None:
        # Те же переменные читает контейнер PostgreSQL в docker-compose.yml.
        user = os.environ.get("POSTGRES_USER", "game_radar")
        password = os.environ.get("POSTGRES_PASSWORD", "")
        database = os.environ.get("POSTGRES_DB", "game_radar")
        host = os.environ.get("POSTGRES_HOST", "db")
        self.DATABASE_URL = (
            f"postgresql+asyncpg://{quote(user, safe='')}:{quote(password, safe='')}"
            f"@{host}:5432/{database}"
        )

        # Общий ключ доступа к операциям /games и /watchlists (заголовок X-API-Key).
        self.API_KEY = os.environ.get("API_KEY", "")

        # mock — вымышленные фиксированные цены без внешних запросов;
        # cheapshark — реальные предложения CheapShark в USD.
        self.PRICE_SOURCE = os.environ.get("PRICE_SOURCE", "mock")

        # Период фонового обновления цен worker'ом.
        self.REFRESH_INTERVAL_SECONDS = int(os.environ.get("REFRESH_INTERVAL_SECONDS", "3600"))
        # Сколько секунд сохранённые цены считаются свежими и не запрашиваются повторно.
        self.REFRESH_MIN_INTERVAL_SECONDS = int(
            os.environ.get("REFRESH_MIN_INTERVAL_SECONDS", "300")
        )


settings = Settings()

# Идентификатор магазина Steam в CheapShark.
STEAM_STORE_ID = "1"
