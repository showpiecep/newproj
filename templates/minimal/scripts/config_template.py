"""Сверить YAML-шаблон с моделью или пересобрать шаблон и схему с --write."""

import argparse
import json
from pathlib import Path

import yaml

from {{ project_slug }}.settings import Config

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_PATH = PROJECT_ROOT / "config.template.yaml"
SCHEMA_PATH = PROJECT_ROOT / "config.schema.json"
SCHEMA_HEADER = f"# yaml-language-server: $schema=./{SCHEMA_PATH.name}\n"


def template_matches(defaults: dict[str, object]) -> bool:
    if not TEMPLATE_PATH.is_file():
        return False

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    try:
        return template.startswith(SCHEMA_HEADER) and yaml.safe_load(template) == defaults
    except yaml.YAMLError:
        return False


def main() -> int:
    # 1. Прочитать режим работы и получить значения по умолчанию из модели.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    arguments = parser.parse_args()
    defaults = Config.model_construct().model_dump(mode="json")
    matches = template_matches(defaults)

    # 2. Пересобрать шаблон и схему или сверить версионируемый шаблон.
    if arguments.write:
        if not matches:
            template = SCHEMA_HEADER + yaml.safe_dump(defaults, allow_unicode=True, sort_keys=False)
            TEMPLATE_PATH.write_text(template, encoding="utf-8")
        schema = json.dumps(Config.model_json_schema(), ensure_ascii=False, indent=2)
        SCHEMA_PATH.write_text(schema + "\n", encoding="utf-8")
        return 0

    if matches:
        return 0

    print("YAML-шаблон конфигурации расходится с моделью. Выполните make config-template.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
