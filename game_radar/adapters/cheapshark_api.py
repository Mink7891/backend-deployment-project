"""HTTP-адаптер CheapShark API (https://apidocs.cheapshark.com/)."""

from __future__ import annotations

import logging
from decimal import InvalidOperation

import httpx

from game_radar.errors import game_not_found, price_provider_unavailable
from game_radar.mapping.cheapshark_mapper import (
    map_cheapshark_game_to_provider_game,
    map_cheapshark_search_to_provider_games,
)
from game_radar.schemas.price_provider import ProviderGame

logger = logging.getLogger(__name__)


class CheapSharkApi:
    """GET /games?title=... — поиск, GET /games?id=... — предложения игры."""

    source = "cheapshark"

    def __init__(self) -> None:
        self._client = httpx.AsyncClient(
            base_url="https://www.cheapshark.com/api/1.0",
            timeout=10,
            headers={"User-Agent": "GameRadar-Educational/0.1"},
        )

    async def _get_games(self, params: dict[str, object]) -> object:
        try:
            response = await self._client.get("/games", params=params)
            # Для неизвестной игры CheapShark отвечает 404 с пустым списком.
            if response.status_code != 404:
                response.raise_for_status()
            return response.json()
        except (httpx.HTTPError, ValueError) as exc:
            logger.error("CheapShark request failed: %s", type(exc).__name__)
            raise price_provider_unavailable() from None

    async def search(self, query: str, limit: int = 20) -> list[ProviderGame]:
        payload = await self._get_games({"title": query, "limit": limit})
        try:
            return map_cheapshark_search_to_provider_games(payload, limit)
        except (KeyError, TypeError, ValueError, InvalidOperation):
            raise price_provider_unavailable() from None

    async def get_game(self, game_id: str) -> ProviderGame:
        payload = await self._get_games({"id": game_id})
        if not payload:
            raise game_not_found()
        try:
            return map_cheapshark_game_to_provider_game(payload, game_id)
        except (KeyError, TypeError, ValueError, InvalidOperation):
            raise price_provider_unavailable() from None
