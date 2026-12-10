from inspect import signature
from pathlib import Path
from typing import Self

import yaml
from openai import AsyncOpenAI
from openai.types.chat.completion_create_params import CompletionCreateParamsNonStreaming
from pydantic import BaseModel, ConfigDict, Field, JsonValue, TypeAdapter, model_validator

COMPLETION_PARAMS = TypeAdapter(CompletionCreateParamsNonStreaming)
CLIENT_SIGNATURE = signature(AsyncOpenAI)
CLIENT_RESERVED = {"api_key", "admin_api_key", "webhook_secret", "http_client", "workload_identity"}
REQUEST_RESERVED = {"messages", "stream"}
EXTRA_BODY_RESERVED = REQUEST_RESERVED | {"model"}


class CompletionProfile(BaseModel):
    """Параметры подключения и запроса OpenAI-совместимой модели."""

    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)

    credential: str = Field(min_length=1)
    transport: str | None = Field(default=None, min_length=1)
    client: dict[str, JsonValue]
    request: dict[str, JsonValue]
    extra_body: dict[str, JsonValue] = Field(default_factory=dict)

    @classmethod
    def load(cls, path: Path) -> Self:
        """Прочитать профиль и проверить его до создания клиента."""
        try:
            return cls.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
        except (OSError, ValueError, TypeError, yaml.YAMLError) as error:
            raise ValueError(f"Профиль LLM {path}: {error}") from error

    @model_validator(mode="after")
    def check_sdk_options(self) -> Self:
        blocked = (
            CLIENT_RESERVED.intersection(self.client)
            | REQUEST_RESERVED.intersection(self.request)
            | EXTRA_BODY_RESERVED.intersection(self.extra_body)
        )
        if blocked:
            names = ", ".join(sorted(blocked))
            raise ValueError(f"Параметры задаются приложением, а не профилем: {names}")

        CLIENT_SIGNATURE.bind(**self.client)
        options = COMPLETION_PARAMS.validate_python(
            {**self.request, "messages": []}, strict=True, extra="forbid"
        )
        COMPLETION_PARAMS.dump_python(options, mode="json")

        return self
