"""Точка входа: приложение FastAPI."""

from __future__ import annotations

import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException

from game_radar.api.v1.api_v1 import api_v1_router
from game_radar.database.session import close_db_session
from game_radar.dependencies.dispatcher_register import init_dispatcher
from game_radar.errors import ServiceError
from game_radar.utils.errors_handlers import (
    generic_exception_handler,
    http_exception_handler,
    service_error_handler,
    validation_exception_handler,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Схема БД создаётся миграциями (`alembic upgrade head`) до запуска приложения."""
    init_dispatcher()
    try:
        yield
    finally:
        await close_db_session()


app = FastAPI(
    title="Game Radar",
    version="0.2.0",
    description=(
        "Мониторинг цен на игры: поиск, wishlist с желаемой ценой, история цен "
        "и журнал достижения порога. Доступ по заголовку X-API-Key. "
        "Цены в USD возвращаются точными десятичными строками."
    ),
    lifespan=lifespan,
)

app.add_exception_handler(ServiceError, service_error_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

app.include_router(api_v1_router)
