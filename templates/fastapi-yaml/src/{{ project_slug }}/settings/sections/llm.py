from pydantic import Field, SecretStr

from .base import Base


class LlmSettings(Base):
    """Профиль из configs/models и ключи провайдеров из локального конфига."""

    profile: str | None = Field(default=None, pattern=r"^[a-zA-Z0-9][a-zA-Z0-9_-]*$")
    api_keys: dict[str, SecretStr] = Field(default_factory=dict)
