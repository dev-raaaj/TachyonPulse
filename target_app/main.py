
"""
TachyonPulse - Target Workload Simulator

Purpose:
1. Simulate a healthy async endpoint.
2. Simulate an intentionally blocked event loop.
3. Simulate a normal asynchronous waiting operation.

WARNING:
This application is for local profiling experiments only.
Do not expose it to production or public networks.
"""

import asyncio
import time

from fastapi import FastAPI

app = FastAPI(
    title="TachyonPulse Target Workload",
    description="Test application for performance profiling.",
    version="0.1.0",
)


@app.get("/")
async def home():
    return {
        "application": "TachyonPulse Target",
        "status": "running",
        "message": "Workload simulator is ready",
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "target-workload",
    }


@app.get("/normal")
async def normal_endpoint():
    """A healthy asynchronous endpoint."""
    await asyncio.sleep(0.1)

    return {
        "endpoint": "normal",
        "status": "completed",
    }


@app.get("/async-wait")
async def async_wait():
    """Non-blocking asynchronous waiting."""
    await asyncio.sleep(5)

    return {
        "endpoint": "async-wait",
        "status": "completed",
    }



@app.get("/blocker")
async def blocking_endpoint():
    """
    Controlled blocking test.
    Intentionally blocks the event loop for 2 seconds.
    """
    start_time = time.perf_counter()

    time.sleep(2.0)

    elapsed = time.perf_counter() - start_time

    return {
        "endpoint": "blocker",
        "blocking_time_ms": round(elapsed * 1000, 2),
        "status": "completed",
        "warning": "Controlled 2-second event-loop blocking test",
    }
