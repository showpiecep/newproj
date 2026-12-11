from pathlib import Path

from .profile import CompletionProfile

DEFAULT_PROFILES_DIR = Path("configs/models")

__all__ = ["DEFAULT_PROFILES_DIR", "CompletionProfile"]
