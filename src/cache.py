"""Cache layer — TTL-based caching for API responses."""

import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any, Optional


class Cache:
    """
    Simple file-based cache with TTL support.

    Usage:
        cache = Cache(ttl=300)  # 5 min TTL
        cache.set("protocols:eth", data)
        data = cache.get("protocols:eth")
    """

    def __init__(
        self,
        cache_dir: Optional[str] = None,
        ttl: int = 300,
        max_size: int = 1000,
    ):
        self.cache_dir = Path(cache_dir or os.path.expanduser("~/.cache/defi-analyzer"))
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.ttl = ttl
        self.max_size = max_size
        self._memory: dict[str, tuple[float, Any]] = {}

    def _key_path(self, key: str) -> Path:
        hashed = hashlib.md5(key.encode()).hexdigest()
        return self.cache_dir / f"{hashed}.json"

    def get(self, key: str) -> Optional[Any]:
        """Get value from cache. Returns None if expired or missing."""
        # Check memory cache first
        if key in self._memory:
            ts, data = self._memory[key]
            if time.time() - ts < self.ttl:
                return data
            del self._memory[key]

        # Check disk cache
        path = self._key_path(key)
        if not path.exists():
            return None

        try:
            with open(path, "r") as f:
                payload = json.load(f)
            ts = payload.get("ts", 0)
            if time.time() - ts >= self.ttl:
                path.unlink(missing_ok=True)
                return None
            data = payload.get("data")
            self._memory[key] = (ts, data)
            return data
        except (json.JSONDecodeError, KeyError, OSError):
            path.unlink(missing_ok=True)
            return None

    def set(self, key: str, value: Any) -> None:
        """Store value in cache."""
        ts = time.time()
        self._memory[key] = (ts, value)

        # Persist to disk
        path = self._key_path(key)
        try:
            with open(path, "w") as f:
                json.dump({"ts": ts, "data": value}, f)
        except OSError:
            pass

        self._evict()

    def invalidate(self, key: str) -> None:
        """Remove a specific key from cache."""
        self._memory.pop(key, None)
        self._key_path(key).unlink(missing_ok=True)

    def clear(self) -> None:
        """Clear all cached data."""
        self._memory.clear()
        for f in self.cache_dir.glob("*.json"):
            f.unlink(missing_ok=True)

    def _evict(self) -> None:
        """Evict oldest entries if cache exceeds max_size."""
        files = sorted(self.cache_dir.glob("*.json"), key=lambda f: f.stat().st_mtime)
        while len(files) > self.max_size:
            oldest = files.pop(0)
            oldest.unlink(missing_ok=True)

    def stats(self) -> dict:
        """Return cache statistics."""
        files = list(self.cache_dir.glob("*.json"))
        return {
            "memory_entries": len(self._memory),
            "disk_entries": len(files),
            "cache_dir": str(self.cache_dir),
            "ttl": self.ttl,
        }


# Global cache instance
_default_cache: Optional[Cache] = None


def get_cache(ttl: int = 300) -> Cache:
    """Get or create the global cache instance."""
    global _default_cache
    if _default_cache is None:
        _default_cache = Cache(ttl=ttl)
    return _default_cache
