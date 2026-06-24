"""Tests for the cache layer — these should pass after the bugs are fixed."""
import pytest


def test_cache_set_and_get(cache):
    cache.set("key1", {"data": 42})
    assert cache.get("key1") == {"data": 42}


def test_cache_expiry(cache):
    cache.set("expires_fast", "value", ttl=0)
    import time
    time.sleep(0.01)
    assert cache.get("expires_fast") is None


def test_cache_invalidate_prefix(cache):
    cache.set("items:list:1:20", "page1")
    cache.set("items:list:2:20", "page2")
    cache.set("items:1", "single")
    cache.invalidate_prefix("items:list:")
    assert cache.get("items:list:1:20") is None
    assert cache.get("items:list:2:20") is None
    assert cache.get("items:1") == "single"


def test_cache_clear(cache):
    cache.set("a", 1)
    cache.set("b", 2)
    cache.clear()
    assert cache.size() == 0


def test_concurrent_set(cache):
    """Verify no race condition on concurrent cache sets."""
    import asyncio

    async def set_many():
        tasks = [cache.set(f"key_{i}", i) for i in range(100)]
        await asyncio.gather(*tasks)

    asyncio.run(set_many())
    assert cache.size() == 100
