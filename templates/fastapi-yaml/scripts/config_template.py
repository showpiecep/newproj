"""Сверка YAML-шаблона, схем конфигурации и профилей LLM.

С `--write` пересобирает шаблон и JSON Schema из моделей. Без аргументов сверяет
артефакты без записи. В обоих режимах проверяет YAML-профили и возвращает код 1
при ошибках.

На коммите (см. `.pre-commit-config.yaml`) запускается `--write`: если файлы
изменились, pre-commit останавливает коммит, а обновлённые артефакты остаётся
добавить. Сверка без записи — для `make config-check` и CI.
"""

import argparse
import sys
from pathlib import Path

from {{ project_slug }}.infrastructure.llm.profiles import DEFAULT_PROFILES_DIR, CompletionProfile
from {{ project_slug }}.settings import Config
from {{ project_slug }}.settings.artifacts import config_artifacts_problems, write_config_artifacts
from {{ project_slug }}.settings.artifacts.schema import schema_problems, write_config_schema

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_PATH = PROJECT_ROOT / "config.template.yaml"
PROFILES_DIR = PROJECT_ROOT / DEFAULT_PROFILES_DIR
PROFILE_SCHEMA_PATH = PROFILES_DIR / "profile.schema.json"


def profile_problems(profiles_dir: Path) -> list[str]:
    problems: list[str] = []
    for path in sorted(profiles_dir.glob("*.yaml")):
        try:
            CompletionProfile.load(path)
        except ValueError as error:
            problems.append(str(error))

    return problems


def main() -> int:
    # 1. Определить режим проверки и путь к YAML-шаблону.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="пересобрать шаблон и схему")
    parser.add_argument("--path", type=Path, default=TEMPLATE_PATH, help="файл шаблона")
    arguments = parser.parse_args()

    # 2. Обновить артефакты или сверить их с моделями.
    problems: list[str] = []
    if arguments.write:
        write_config_artifacts(Config, arguments.path)
        PROFILES_DIR.mkdir(parents=True, exist_ok=True)
        write_config_schema(CompletionProfile, PROFILE_SCHEMA_PATH)
    else:
        problems.extend(config_artifacts_problems(Config, arguments.path))
        problems.extend(schema_problems(CompletionProfile, PROFILE_SCHEMA_PATH))

    # 3. Проверить все YAML-профили и вывести результат.
    problems.extend(profile_problems(PROFILES_DIR))
    return report_problems(problems, artifacts_written=arguments.write)


def report_problems(problems: list[str], *, artifacts_written: bool) -> int:
    if artifacts_written:
        print("YAML-шаблон и схемы конфигурации пересобраны.")
    if problems:
        print("Ошибки конфигурации:")
        for problem in problems:
            print(f"  - {problem}")
        return 1

    print("YAML-шаблон, схемы и профили LLM прошли проверку.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
