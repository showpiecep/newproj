from pathlib import Path

import pytest

from {{ project_slug }}.main import run
from {{ project_slug }}.settings import Config


def test_run_uses_defaults_without_config(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    run()

    app = Config().app
    assert capsys.readouterr().out == f"{app.name}: seed={app.seed}\n"
