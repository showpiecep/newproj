from collections.abc import Callable, Mapping
from dataclasses import dataclass

from openai import AsyncOpenAI
from pydantic import JsonValue, SecretStr


@dataclass(frozen=True)
class OpenAIConnection:
    """Данные для сборки SDK-клиента выбранного профиля."""

    options: Mapping[str, JsonValue]
    credential: SecretStr


# Для параметров своего транспорта объявите Pydantic-модель и валидируйте
# профиль до создания HTTP-клиента. Переиспользуйте этот валидатор в офлайн-проверке.
OpenAIClientFactory = Callable[[OpenAIConnection], AsyncOpenAI]
