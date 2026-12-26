import asyncio
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Query
from target_app.cpu_workload import run_cpu_workload

from target_app.async_tasks import heartbeat_worker
from target_app.memory_workload import run_memory_workload

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Shared workload statistics
    app.state.metrics = {
        "heartbeat_count": 0,
        "last_heartbeat": None
    }

    # Start background asyncio worker
    worker = asyncio.create_task(
        heartbeat_worker(app.state.metrics)
    )

    print("[TACHYONPULSE] Background worker started")

    yield

    # Gracefully stop background worker
    worker.cancel()

    try:
        await worker
    except asyncio.CancelledError:
        print("[TACHYONPULSE] Background worker stopped")


app = FastAPI(
    title="TachyonPulse Target Workload",
    description="FastAPI workload simulator for profiling",
    version="0.1.0",
    lifespan=lifespan
)


@app.get("/")
async def root():
    return {
        "app": "TachyonPulse Target Workload",
        "status": "running"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.get("/normal")
async def normal():
    await asyncio.sleep(0.1)
    return {"workload": "normal", "status": "completed"}


@app.get("/async-wait")
async def async_wait():
    await asyncio.sleep(5)
    return {"workload": "async-wait", "status": "completed"}


@app.get("/blocker")
async def blocker():
    start = time.perf_counter()

    # Intentionally blocks the event loop for profiling tests
    time.sleep(2.0)

    elapsed = time.perf_counter() - start

    return {
        "workload": "event-loop-blocking",
        "elapsed_seconds": round(elapsed, 2),
        "warning": "This endpoint intentionally blocks the event loop"
    }


@app.get("/workload/status")
async def workload_status():
    return app.state.metrics

@app.get("/cpu")
def cpu_spike(
    iterations: int = Query(
        default=500_000,
        ge=10_000,
        le=2_000_000
    )
):
    return run_cpu_workload(iterations)

@app.get("/memory")
def memory_spike(
    megabytes: int = Query(
        default=32,
        ge=1,
        le=64
    ),
    hold_seconds: int = Query(
        default=3,
        ge=0,
        le=10
    )
):
    return run_memory_workload(
        megabytes=megabytes,
        hold_seconds=hold_seconds
    )