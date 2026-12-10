from collections.abc import Mapping
from pathlib import Path

from ..infrastructure.llm import DEFAULT_PROFILES_DIR, OpenAIClientFactory
from ..observability import configure_logging
from ..settings import AppSettings, Config
from ..settings.artifacts import write_config_artifacts
from .app import Application


def bootstrap(
    config_path: str | Path = "config.yaml",
    *,
    llm_client_factories: Mapping[str, OpenAIClientFactory] | None = None,
) -> Application:
    """Generate the config template and schema, load config and assemble the application."""

    config_path = Path(config_path)
    default_template_path = config_path.parent / AppSettings().config_template_path
    write_config_artifacts(Config, default_template_path)

    config = Config.load(config_path)
    configure_logging(config.logging)

    configured_template_path = Path(config.app.config_template_path)
    if not configured_template_path.is_absolute():
        configured_template_path = config_path.parent / configured_template_path

    if configured_template_path != default_template_path:
        write_config_artifacts(Config, configured_template_path)

    return Application(
        config,
        profiles_dir=config_path.parent / DEFAULT_PROFILES_DIR,
        llm_client_factories=llm_client_factories,
    )
