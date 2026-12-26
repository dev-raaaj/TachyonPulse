import asyncio
import time


async def heartbeat_worker(metrics):
    """
    Background coroutine that periodically updates workload statistics.
    """

    while True:
        metrics["heartbeat_count"] += 1
        metrics["last_heartbeat"] = time.time()

        print(
            f"[ASYNC WORKER] Heartbeat: "
            f"{metrics['heartbeat_count']}"
        )

        await asyncio.sleep(2)