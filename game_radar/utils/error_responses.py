"""Документирование ошибочных ответов в Swagger."""

from __future__ import annotations

from typing import Any

from game_radar.errors import (
    ServiceError,
    game_already_in_watchlist,
    price_provider_unavailable,
    unauthorized,
    watchlist_not_found,
)
from game_radar.schemas.errors import ProblemDetails


def problem_from(exc: ServiceError) -> ProblemDetails:
    """Единый вид ошибки и для реального ответа, и для примеров в Swagger."""
    return ProblemDetails(
        type=f"urn:game-radar:error:{exc.code}",
        status=exc.status,
        title=exc.title,
        detail=exc.detail,
        code=exc.code,
    )


def validation_error() -> ServiceError:
    return ServiceError(
        "VALIDATION_ERROR", 422, "Ошибка валидации", "Ошибка валидации входных данных"
    )


def internal_error() -> ServiceError:
    return ServiceError(
        "INTERNAL_ERROR", 500, "Внутренняя ошибка сервера", "Непредвиденная ошибка сервера"
    )


EXAMPLES = {
    error.status: problem_from(error)
    for error in (
        unauthorized(),
        watchlist_not_found(),
        game_already_in_watchlist(),
        validation_error(),
        internal_error(),
        price_provider_unavailable(),
    )
}


def get_error_responses(*codes: int) -> dict[int | str, dict[str, Any]]:
    """Генерирует параметр responses эндпоинта по HTTP-кодам."""
    return {
        code: {
            "description": EXAMPLES[code].title,
            "content": {
                "application/problem+json": {
                    "schema": ProblemDetails.model_json_schema(),
                    "example": EXAMPLES[code].model_dump(),
                }
            },
        }
        for code in codes
    }
