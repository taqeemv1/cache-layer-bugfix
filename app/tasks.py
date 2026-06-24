import asyncio
from typing import Optional


_background_task: Optional[asyncio.Task] = None
_running = False


def start_background_refresh(cache, storage):
    """Start background cache refresh loop.

    BUGS:
    1. No error handling — if refresh_expired() raises, the task dies silently
    2. No graceful shutdown — _running flag is checked but task may be mid-execution
    3. Double-start possible — calling this twice creates two loops
    """
    global _background_task, _running
    if _background_task is not None:
        return

    _running = True

    async def _loop():
        global _running
        while _running:
            await cache.refresh_expired()
            await asyncio.sleep(60)

    _background_task = asyncio.create_task(_loop())


def stop_background_refresh():
    """Stop background refresh loop.

    BUG: Doesn't await the task — it's cancelled but the running iteration
    may complete or raise. The Cache.refresh_expired() call inside the loop
    has its own race conditions.
    """
    global _background_task, _running
    _running = False
    if _background_task:
        _background_task.cancel()
        _background_task = None
