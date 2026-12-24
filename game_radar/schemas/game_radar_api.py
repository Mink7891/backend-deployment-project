"""Pydantic-схемы запросов и ответов API: snake_case в Python, camelCase в JSON."""

from __future__ import annotations

from decimal import Decimal
from typing import Literal, Self

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)
from pydantic.alias_generators import to_camel

from game_radar.schemas.types import GameId, Money


class DTO(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        frozen=True,
        populate_by_name=True,
        serialize_by_alias=True,
        alias_generator=to_camel,
        extra="forbid",
    )


# --- Запросы ---


class CreateWatchlistRequest(DTO):
    """Создание списка наблюдения."""

    name: str = Field(description="Название списка, 1–100 символов.", min_length=1, max_length=100)

    @field_validator("name", mode="before")
    @classmethod
    def strip_name(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class AddItemRequest(DTO):
    """Добавление игры и порога цены в список."""

    game_id: GameId = Field(
        description="Идентификатор CheapShark: от 1 до 32 цифр, это не Steam App ID."
    )
    target_price: Money = Field(description="Желаемая цена в USD.")
    steam_only: bool = Field(True, description="Учитывать только предложения магазина Steam.")


class UpdateItemRequest(DTO):
    """Изменение хотя бы одного поля; null запрещён."""

    target_price: Money | None = Field(None, description="Желаемая цена в USD.")
    steam_only: bool | None = Field(
        None, description="Учитывать только предложения магазина Steam."
    )

    @model_validator(mode="after")
    def require_patch_fields(self) -> Self:
        if not self.model_fields_set:
            raise ValueError("Provide targetPrice or steamOnly")
        if any(getattr(self, name) is None for name in self.model_fields_set):
            raise ValueError("Patch fields cannot be null")
        return self


# --- Ответы ---


class HealthResponse(DTO):
    """Готовность базы данных и выбранный источник цен."""

    status: Literal["ok"]
    database: Literal["ready"]
    price_source: Literal["mock", "cheapshark"] = Field(description="Источник цен.")


class GameCard(DTO):
    """Карточка игры."""

    id: str
    title: str
    steam_app_id: str | None
    thumbnail_url: str | None
    cheapest_price: Decimal | None = Field(
        description="Минимальная известная цена; null, если предложений нет."
    )
    currency: Literal["USD"] = "USD"
    source: Literal["mock", "cheapshark"] = Field(description="Источник данных.")


class OfferResponse(DTO):
    """Предложение магазина."""

    deal_id: str
    store_id: str
    store_name: str
    price: Decimal = Field(description="Текущая цена в USD.")
    retail_price: Decimal = Field(description="Обычная цена в USD.")
    savings: Decimal = Field(description="Процент скидки.")
    deal_url: str | None = Field(description="Ссылка на предложение; null для mock.")


class GameDetails(GameCard):
    """Игра с текущими предложениями магазинов."""

    last_refreshed_at: AwareDatetime | None = Field(
        description="Время последнего обновления цен в UTC."
    )
    best_price: Decimal | None = Field(description="Лучшая текущая цена.")
    offers: list[OfferResponse]


class SnapshotResponse(DTO):
    """Наблюдение цены из локальной истории."""

    id: int
    game_id: str
    store_id: str
    deal_id: str
    price: Decimal = Field(description="Цена в USD на момент наблюдения.")
    observed_at: AwareDatetime = Field(description="Время наблюдения в UTC.")
    source: Literal["mock", "cheapshark"]


class WatchlistResponse(DTO):
    """Список наблюдения."""

    id: int
    name: str
    created_at: AwareDatetime


class ItemResponse(DTO):
    """Игра в списке наблюдения."""

    id: int
    game_id: str
    target_price: Decimal = Field(description="Желаемая цена в USD.")
    steam_only: bool
    created_at: AwareDatetime
    game: GameCard
    current_price: Decimal | None = Field(
        description="Лучшая цена с учётом steamOnly; null при отсутствии предложения."
    )
    threshold_met: bool = Field(description="Цена доступна и не превышает targetPrice.")


class WatchlistDetails(WatchlistResponse):
    """Список наблюдения с играми."""

    items: list[ItemResponse]


class SummaryResponse(DTO):
    """Сводка списка."""

    watchlist_id: int
    total_items: int = Field(description="Количество игр в списке.")
    priced_items: int = Field(description="Количество игр с доступной ценой.")
    matched_count: int = Field(description="Количество игр, достигших желаемой цены.")
    current_total: Decimal = Field(description="Сумма доступных цен в USD.")
    currency: Literal["USD"] = "USD"
    source: Literal["mock", "cheapshark", "mixed"] = Field(description="Источник цен.")


class RefreshResponse(DTO):
    """Результат обновления цен списка."""

    watchlist_id: int
    refreshed_games: int = Field(description="Игры, обновлённые у провайдера, без кеша.")
    checked_items: int = Field(description="Количество проверенных игр.")
    matched_count: int = Field(description="Количество игр, достигших желаемой цены.")
    notifications_created: int = Field(description="Количество новых записей журнала.")


class NotificationResponse(DTO):
    """Запись журнала о достижении желаемой цены."""

    id: int
    watchlist_id: int
    item_id: int | None = Field(description="Позиция списка; null после её удаления.")
    game_id: str
    game_title: str
    target_price: Decimal = Field(description="Желаемая цена в USD.")
    observed_price: Decimal = Field(description="Цена, вызвавшая запись, в USD.")
    created_at: AwareDatetime
