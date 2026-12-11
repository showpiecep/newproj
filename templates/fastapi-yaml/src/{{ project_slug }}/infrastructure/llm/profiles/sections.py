from typing import Annotated

from openai import DEFAULT_MAX_RETRIES
from pydantic import AfterValidator, BaseModel, ConfigDict, Field, JsonValue


class ProfileSection(BaseModel):
    """Общие правила YAML-профиля модели."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        hide_input_in_errors=True,
        strict=True,
        use_attribute_docstrings=True,
    )


class ProfileClient(ProfileSection):
    """Параметры подключения к OpenAI-совместимому API."""

    base_url: str | None = None
    """Базовый адрес API. Если отсутствует, адрес выбирает SDK."""

    timeout: float | None = Field(default_factory=lambda: None, gt=0)
    """Таймаут в секундах. При отсутствии поля действует таймаут SDK, явный null отключает его."""

    max_retries: int = Field(default=DEFAULT_MAX_RETRIES, ge=0)
    """Число повторных попыток SDK. 0 отключает повторы."""


class ProfileStreamOptions(ProfileSection):
    """Параметры, которые отправляются только при потоковом запросе."""

    include_usage: bool = False
    include_obfuscation: bool = True


class ProfileRequest(ProfileSection):
    """Модель и основные параметры генерации."""

    model: str = Field(min_length=1)
    temperature: float | None = Field(default=None, ge=0, le=2)
    top_p: float | None = Field(default=None, ge=0, le=1)
    max_completion_tokens: int | None = Field(default=None, ge=1)
    stream_options: ProfileStreamOptions | None = None


_RESERVED_BODY_FIELDS = ("api_key", "messages", "stream", *ProfileRequest.model_fields)


def _check_body_field(name: str) -> str:
    if name in _RESERVED_BODY_FIELDS:
        raise ValueError("Это поле задаётся приложением или в секции request.")

    return name


class ProfileExtraBody(ProfileSection):
    """Параметры вне основного контракта SDK и расширения конкретного провайдера."""

    model_config = ConfigDict(
        extra="allow",
        json_schema_extra={"propertyNames": {"not": {"enum": list(_RESERVED_BODY_FIELDS)}}},
    )

    __pydantic_extra__: dict[Annotated[str, AfterValidator(_check_body_field)], JsonValue] = Field(
        init=False
    )

    top_k: int | None = Field(default=None, ge=0)
    max_tokens: int | None = Field(default=None, ge=1)
    reasoning_effort: str | None = Field(default=None, min_length=1)
