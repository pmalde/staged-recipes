from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional


DEFAULT_CACHE_ENV_VAR = "EDABOT_CACHE_DIR"
DEFAULT_CACHE_SUBDIR = ".cache/edabot"


@dataclass(frozen=True)
class CacheKey:
    namespace: str
    name: str

    def to_filename(self) -> str:
        safe_namespace = self.namespace.replace(os.sep, "_")
        safe_name = self.name.replace(os.sep, "_")
        return f"{safe_namespace}__{safe_name}.json"


def get_cache_dir() -> Path:
    custom_dir = os.getenv(DEFAULT_CACHE_ENV_VAR)
    if custom_dir:
        path = Path(custom_dir).expanduser().resolve()
        path.mkdir(parents=True, exist_ok=True)
        return path
    # default to user cache
    path = Path.home().joinpath(DEFAULT_CACHE_SUBDIR)
    path.mkdir(parents=True, exist_ok=True)
    return path


def _cache_path(key: CacheKey) -> Path:
    return get_cache_dir().joinpath(key.to_filename())


def save_json(key: CacheKey, data: Any) -> Path:
    path = _cache_path(key)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    return path


def load_json(key: CacheKey) -> Optional[Any]:
    path = _cache_path(key)
    if not path.exists():
        return None
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        # Corrupt cache; remove it
        try:
            path.unlink(missing_ok=True)
        except Exception:
            pass
        return None


def is_fresh(key: CacheKey, ttl_seconds: int) -> bool:
    path = _cache_path(key)
    if not path.exists():
        return False
    try:
        mtime = path.stat().st_mtime
    except OSError:
        return False
    age_seconds = max(0, int(__import__("time").time() - mtime))
    return age_seconds <= ttl_seconds


def get_or_set_json(key: CacheKey, ttl_seconds: int, compute_fn: callable) -> Any:
    if is_fresh(key, ttl_seconds):
        cached = load_json(key)
        if cached is not None:
            return cached
    value = compute_fn()
    save_json(key, value)
    return value
