
import asyncio
import time

import httpx

from target_app.main import app


async def measure_concurrent_requests(endpoint: str):
    """
    Sends two requests concurrently and measures total execution time.
    """

    transport = httpx.ASGITransport(app=app)

    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://test"
    ) as client:

        start = time.perf_counter()

        responses = await asyncio.gather(
            client.get(endpoint, params={"duration_seconds": 0.5}),
            client.get(endpoint, params={"duration_seconds": 0.5})
        )

        elapsed = time.perf_counter() - start

    for response in responses:
        assert response.status_code == 200

    return elapsed


def test_blocking_requests_run_sequentially():
    elapsed = asyncio.run(
        measure_concurrent_requests("/comparison/blocking")
    )

    print(f"\nBlocking requests: {elapsed:.2f} seconds")

    # Two 0.5-second blocking operations should take approximately 1 second.
    assert elapsed >= 0.9


def test_nonblocking_requests_overlap():
    elapsed = asyncio.run(
        measure_concurrent_requests("/comparison/nonblocking")
    )

    print(f"\nNon-blocking requests: {elapsed:.2f} seconds")

    # Two 0.5-second async waits should overlap.
    assert elapsed < 0.9
