from collections.abc import AsyncGenerator, Mapping, Sequence
from contextlib import asynccontextmanager
from pathlib import Path

from openai import AsyncOpenAI, AsyncStream
from openai.types.chat import ChatCompletion, ChatCompletionChunk, ChatCompletionMessageParam
from openai.types.chat.completion_create_params import (
    CompletionCreateParamsNonStreaming,
    CompletionCreateParamsStreaming,
)
from pydantic import SecretStr, TypeAdapter

from ...settings import LlmSettings
from .connection import OpenAIClientFactory, OpenAIConnection
from .profiles import CompletionProfile

COMPLETION_PARAMS = TypeAdapter(CompletionCreateParamsNonStreaming)
STREAM_PARAMS = TypeAdapter(CompletionCreateParamsStreaming)


class OpenAIModel:
    """Chat Completions с настройками выбранного профиля."""

    def __init__(self, client: AsyncOpenAI, profile: CompletionProfile) -> None:
        self._client = client
        self._profile = profile

    async def complete(self, messages: Sequence[ChatCompletionMessageParam]) -> ChatCompletion:
        options = self._profile.request.model_dump(exclude_unset=True, exclude={"stream_options"})
        params = COMPLETION_PARAMS.validate_python({**options, "messages": []}, extra="forbid")
        params["messages"] = messages

        return await self._client.chat.completions.create(
            **params, extra_body=self._profile.extra_body.model_dump(exclude_unset=True)
        )

    async def stream(
        self, messages: Sequence[ChatCompletionMessageParam]
    ) -> AsyncStream[ChatCompletionChunk]:
        options = self._profile.request.model_dump(exclude_unset=True)
        params = STREAM_PARAMS.validate_python(
            {**options, "messages": [], "stream": True}, extra="forbid"
        )
        params["messages"] = messages

        return await self._client.chat.completions.create(
            **params, extra_body=self._profile.extra_body.model_dump(exclude_unset=True)
        )


@asynccontextmanager
async def open_model(
    settings: LlmSettings,
    profiles_dir: Path,
    *,
    client_factories: Mapping[str, OpenAIClientFactory] | None = None,
) -> AsyncGenerator[OpenAIModel | None]:
    """Открыть клиент выбранного профиля на время жизни приложения."""
    # 1. Загрузить выбранный профиль, если интеграция включена.
    if settings.profile is None:
        yield None
        return

    profile = CompletionProfile.load(profiles_dir / f"{settings.profile}.yaml")
    factory = _select_factory(profile.transport, client_factories)

    # 2. Получить ключ из локальной конфигурации.
    secret = settings.api_keys.get(profile.credential)
    api_key = secret.get_secret_value().strip() if secret is not None else ""
    if not api_key or (api_key.startswith("<") and api_key.endswith(">")):
        raise ValueError(f"В config.yaml не указан ключ llm.api_keys.{profile.credential}")

    # 3. Открыть клиент выбранного транспорта и управлять его жизненным циклом.
    options = profile.client.model_dump(exclude_unset=True)
    connection = OpenAIConnection(options=options, credential=SecretStr(api_key))
    async with factory(connection) as client:
        yield OpenAIModel(client, profile)


def _select_factory(
    name: str | None, factories: Mapping[str, OpenAIClientFactory] | None
) -> OpenAIClientFactory:
    if name is None:
        return _default_client
    if factories is None or name not in factories:
        raise ValueError(f"Для транспорта LLM {name!r} не зарегистрирована фабрика клиента")

    return factories[name]


def _default_client(connection: OpenAIConnection) -> AsyncOpenAI:
    return AsyncOpenAI(api_key=connection.credential.get_secret_value(), **connection.options)
