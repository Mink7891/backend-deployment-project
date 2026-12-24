"""Обработчики исключений FastAPI: все ошибки в формате RFC 9457 Problem Details."""

from __future__ import annotations

import logging

from fastapi import Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from game_radar.errors import ServiceError
from game_radar.utils.error_responses import internal_error, problem_from, validation_error

logger = logging.getLogger(__name__)


def _problem(
    exc: ServiceError, headers: dict[str, str] | None = None, **extra: object
) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status,
        content={**problem_from(exc).model_dump(), **extra},
        headers=headers,
        media_type="application/problem+json",
    )


async def service_error_handler(request: Request, exc: ServiceError) -> JSONResponse:
    return _problem(exc)


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Ошибки самого фреймворка: неизвестный маршрут, неподдерживаемый метод."""
    error = ServiceError("HTTP_ERROR", exc.status_code, "Ошибка HTTP", exc.detail)
    return _problem(error, headers=exc.headers)


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    errors = [{key: error[key] for key in ("loc", "msg", "type")} for error in exc.errors()]
    return _problem(validation_error(), errors=jsonable_encoder(errors))


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error("unexpected_error", exc_info=exc)
    return _problem(internal_error())
