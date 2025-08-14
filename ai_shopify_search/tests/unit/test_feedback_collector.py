"""
Feedback Collector tests. API-deel wordt geskipt tenzij RUN_INTEGRATION_API=1.
"""

import asyncio
import os

import pytest


@pytest.mark.asyncio
async def test_feedback_collector():
    # Placeholder unit-test; geen externe calls
    await asyncio.sleep(0)
    assert True


@pytest.mark.skipif(
    os.getenv("RUN_INTEGRATION_API") != "1", reason="Requires running API server"
)
@pytest.mark.asyncio
async def test_feedback_api():
    # Deze test vereist een draaiende server; skip als env-flag niet gezet is
    import aiohttp

    base_url = "http://localhost:8000"
    async with aiohttp.ClientSession() as session:
        async with session.get(f"{base_url}/api/feedback/health") as response:
            assert response.status == 200
