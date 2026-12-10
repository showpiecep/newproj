from enum import StrEnum

from .base import Base


class LogLevel(StrEnum):
    """Поддерживаемые уровни логирования в конфигурации проекта."""

    TRACE = "TRACE"
    """Подробная трассировка отдельных шагов выполнения."""

    DEBUG = "DEBUG"
    """Диагностика внутреннего состояния при отладке."""

    INFO = "INFO"
    """События штатной работы приложения."""

    WARNING = "WARNING"
    """Отклонение, после которого приложение может продолжить работу."""

    ERROR = "ERROR"
    """Ошибка, из-за которой операция не завершилась."""

    CRITICAL = "CRITICAL"
    """Критический сбой, ставящий под угрозу работу приложения."""


class LoggingSettings(Base):
    level: LogLevel = LogLevel.INFO
    serialize: bool = False
