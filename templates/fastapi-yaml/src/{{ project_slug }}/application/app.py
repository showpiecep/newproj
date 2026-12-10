from collections.abc import AsyncGenerator, Mapping
from contextlib import asynccontextmanager
from pathlib import Path

from ..infrastructure.llm import DEFAULT_PROFILES_DIR, OpenAIClientFactory, open_model
from ..settings import Config
from .state import ApplicationState, StatefulFastAPI


class Application:
    """FastAPI application assembly and lifecycle."""

    def __init__(
        self,
        config: Config,
        *,
        profiles_dir: Path = DEFAULT_PROFILES_DIR,
        llm_client_factories: Mapping[str, OpenAIClientFactory] | None = None,
    ) -> None:
        self.config = config
        self.profiles_dir = profiles_dir
        self.llm_client_factories = llm_client_factories

    def create_app(self) -> StatefulFastAPI:
        app = StatefulFastAPI(
            title=self.config.app.name,
            debug=self.config.app.debug,
            lifespan=self.lifespan,
        )
        app.state = ApplicationState()
        return app

    @asynccontextmanager
    async def lifespan(self, app: StatefulFastAPI) -> AsyncGenerator[None]:
        app.state.config = self.config

        async with open_model(
            self.config.llm, self.profiles_dir, client_factories=self.llm_client_factories
        ) as model:
            app.state.llm = model
            yield
