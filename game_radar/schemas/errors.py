"""Схема ошибки по RFC 9457 Problem Details."""

from pydantic import BaseModel, Field


class ProblemDetails(BaseModel):
    type: str = Field(description="Идентификатор типа ошибки.")
    status: int = Field(description="HTTP-статус.")
    title: str = Field(description="Краткое описание ошибки.")
    detail: str = Field(description="Подробное описание ошибки.")
    code: str = Field(description="Внутренний код ошибки.")
