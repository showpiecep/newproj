from pathlib import Path
from typing import Self

import yaml
from pydantic import BaseModel, ConfigDict, Field


class AppSettings(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = "{{ project_name_literal[1:-1] }}"  # fmt: skip
    seed: int = Field(default=42, description="Зерно генераторов случайных чисел.")


class Config(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    app: AppSettings = AppSettings()

    @classmethod
    def load(cls, path: str | Path | None = None) -> Self:
        config_path = Path("config.yaml") if path is None else Path(path)
        try:
            contents = config_path.read_text(encoding="utf-8")
        except FileNotFoundError:
            if path is not None:
                raise
            return cls()

        data = yaml.safe_load(contents)
        return cls.model_validate({} if data is None else data)
