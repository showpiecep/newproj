from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest
import yaml
from fastapi.testclient import TestClient
from openai import AsyncOpenAI

from {{ project_slug }}.application import bootstrap
from {{ project_slug }}.infrastructure.llm import client as llm_client

MESSAGES = [{"role": "user", "content": "ping"}]


def write_settings(
    tmp_path: Path, selected: str, *, transport: str | None = None, **request: object
) -> Path:
    profiles = tmp_path / "configs" / "models"
    profiles.mkdir(parents=True)
    for name in ("first", "second"):
        profile = {
            "credential": name,
            "transport": transport,
            "client": {"base_url": f"https://{name}.example/v1", "timeout": 30},
            "request": {"model": f"model-{name}", "temperature": 0.2, **request},
            "extra_body": {"top_k": 20},
        }
        (profiles / f"{name}.yaml").write_text(yaml.safe_dump(profile), encoding="utf-8")

    config_path = tmp_path / "config.yaml"
    settings = {
        "llm": {"profile": selected, "api_keys": {"first": "key-first", "second": "key-second"}}
    }
    config_path.write_text(yaml.safe_dump(settings), encoding="utf-8")
    return config_path


@pytest.mark.parametrize("selected", ["first", "second"])
def test_selected_profile_supplies_chat_options(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, selected: str
) -> None:
    config_path = write_settings(tmp_path, selected, stream_options={"include_usage": True})
    sdk = MagicMock(spec=AsyncOpenAI)
    sdk.__aenter__.return_value = sdk
    sdk.chat.completions.create = AsyncMock()
    factory = MagicMock(return_value=sdk)
    monkeypatch.setattr(llm_client, "AsyncOpenAI", factory)
    app = bootstrap(config_path).create_app()

    with TestClient(app) as client:
        assert app.state.llm is not None
        assert client.portal is not None
        client.portal.call(app.state.llm.complete, MESSAGES)
        client.portal.call(app.state.llm.stream, MESSAGES)

    factory.assert_called_once_with(
        api_key=f"key-{selected}", base_url=f"https://{selected}.example/v1", timeout=30
    )
    standard, streaming = sdk.chat.completions.create.await_args_list
    assert standard.kwargs == {
        "model": f"model-{selected}",
        "messages": MESSAGES,
        "temperature": 0.2,
        "extra_body": {"top_k": 20},
    }
    assert streaming.kwargs == {
        **standard.kwargs,
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    sdk.__aexit__.assert_awaited_once()


def test_typo_in_sdk_request_fails_at_startup(tmp_path: Path) -> None:
    config_path = write_settings(tmp_path, "first", tempertaure=0.3)
    app = bootstrap(config_path).create_app()

    with pytest.raises(ValueError, match="tempertaure"), TestClient(app):
        pass


def test_selected_profile_requires_its_own_key(tmp_path: Path) -> None:
    config_path = write_settings(tmp_path, "second")
    config_path.write_text("llm:\n  profile: second\n  api_keys:\n    first: key-first\n")
    app = bootstrap(config_path).create_app()

    with pytest.raises(ValueError, match=r"llm\.api_keys\.second"), TestClient(app):
        pass


def test_profile_selects_registered_client_factory(tmp_path: Path) -> None:
    config_path = write_settings(tmp_path, "second", transport="custom")
    sdk = MagicMock(spec=AsyncOpenAI)
    sdk.__aenter__.return_value = sdk
    factory = MagicMock(return_value=sdk)
    app = bootstrap(config_path, llm_client_factories={"custom": factory}).create_app()

    with TestClient(app):
        assert app.state.llm is not None

    factory.assert_called_once()
    connection = factory.call_args.args[0]
    assert connection.credential.get_secret_value() == "key-second"
    assert connection.options == {"base_url": "https://second.example/v1", "timeout": 30}
    sdk.__aexit__.assert_awaited_once()


def test_profile_rejects_unknown_transport(tmp_path: Path) -> None:
    config_path = write_settings(tmp_path, "first", transport="unknown")
    app = bootstrap(config_path).create_app()

    with pytest.raises(ValueError, match="не зарегистрирована"), TestClient(app):
        pass
