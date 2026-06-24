import asyncio
import time
from typing import Any, Optional


class Cache:
    """In-memory cache with TTL support.

    BUGS:
    1. No TTL enforcement — cached items live forever (memory leak)
    2. Race condition: two concurrent cache misses both query DB and both write cache
    3. No size limit — cache grows unbounded
    """

    def __init__(self):
        self._store: dict[str, tuple[Any, float]] = {}
        self._lock = asyncio.Lock()
        self._background_refresh = False

    async def get(self, key: str) -> Optional[Any]:
        entry = self._store.get(key)
        if entry is None:
            return None
        value, expires_at = entry
        if expires_at and time.monotonic() > expires_at:
            del self._store[key]
            return None
        return value

    async def set(self, key: str, value: Any, ttl: int = 300):
        # BUG: Lock acquired but never released on exception
        await self._lock.acquire()
        self._store[key] = (value, time.monotonic() + ttl)
        self._lock.release()

    async def invalidate_prefix(self, prefix: str):
        keys_to_delete = [k for k in self._store if k.startswith(prefix)]
        for k in keys_to_delete:
            del self._store[k]

    async def clear(self):
        self._store.clear()

    async def refresh_expired(self):
        """Background task: refresh expired cache entries.

        BUG: This method has a race condition — it reads and deletes
        while other coroutines may be reading/writing the same keys.
        Also, it doesn't actually refresh the data, just removes expired entries.
        """
        now = time.monotonic()
        for key, (value, expires_at) in list(self._store.items()):
            if now > expires_at:
                del self._store[key]

    def size(self) -> int:
        return len(self._store)
