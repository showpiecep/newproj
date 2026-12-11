from pathlib import Path
from typing import Self

import yaml
from pydantic import Field

from .sections import ProfileClient, ProfileExtraBody, ProfileRequest, ProfileSection


class CompletionProfile(ProfileSection):
    """Параметры подключения и запроса OpenAI-совместимой модели."""

    credential: str = Field(min_length=1)
    transport: str | None = Field(default=None, min_length=1)
    client: ProfileClient
    request: ProfileRequest
    extra_body: ProfileExtraBody = Field(default_factory=ProfileExtraBody)

    @classmethod
    def load(cls, path: Path) -> Self:
        """Прочитать профиль и проверить его до создания клиента."""
        try:
            return cls.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
        except (OSError, ValueError, TypeError, yaml.YAMLError) as error:
            raise ValueError(f"Профиль LLM {path}: {error}") from error
