
import asyncio

import httpx

from target_app.main import app


async def make_request(endpoint, params=None):
    transport = httpx.ASGITransport(app=app)

    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://test"
    ) as client:
        return await client.get(endpoint, params=params)


def test_health_endpoint():
    response = asyncio.run(make_request("/health"))

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_cpu_workload():
    response = asyncio.run(
        make_request("/cpu", {"iterations": 10000})
    )

    assert response.status_code == 200
    assert response.json()["workload"] == "cpu-intensive"


def test_cpu_rejects_invalid_iterations():
    response = asyncio.run(
        make_request("/cpu", {"iterations": 5000000})
    )

    assert response.status_code == 422


def test_memory_workload():
    response = asyncio.run(
        make_request(
            "/memory",
            {"megabytes": 1, "hold_seconds": 0}
        )
    )

    assert response.status_code == 200
    assert response.json()["allocated_megabytes"] == 1


def test_memory_rejects_invalid_allocation():
    response = asyncio.run(
        make_request("/memory", {"megabytes": 100})
    )

    assert response.status_code == 422


def test_background_worker_updates_metrics():
    async def check_worker():
        transport = httpx.ASGITransport(app=app)

        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=transport,
                base_url="http://test"
            ) as client:

                first = await client.get("/workload/status")
                initial_count = first.json()["heartbeat_count"]

                await asyncio.sleep(2.2)

                second = await client.get("/workload/status")
                updated_count = second.json()["heartbeat_count"]

                assert updated_count > initial_count

    asyncio.run(check_worker())
