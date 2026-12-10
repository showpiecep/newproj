from pathlib import Path

from .profile import COMPLETION_PARAMS, CompletionProfile

DEFAULT_PROFILES_DIR = Path("configs/models")

__all__ = ["COMPLETION_PARAMS", "DEFAULT_PROFILES_DIR", "CompletionProfile"]
