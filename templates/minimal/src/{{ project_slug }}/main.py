from .settings import Config


def run() -> None:
    """Точка входа проекта: `make run`."""
    # 1. Загрузить настройки проекта.
    config = Config.load()

    # 2. Показать имя проекта и активный seed.
    print(f"{config.app.name}: seed={config.app.seed}")


if __name__ == "__main__":
    run()
