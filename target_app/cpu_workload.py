
import math
import time


def run_cpu_workload(iterations: int = 500_000):
    """
    Performs CPU-intensive mathematical calculations.

    The iteration limit keeps the workload bounded and safe.
    """

    if not 10_000 <= iterations <= 2_000_000:
        raise ValueError(
            "Iterations must be between 10,000 and 2,000,000"
        )

    start_time = time.perf_counter()

    result = 0.0

    for i in range(1, iterations + 1):
        result += math.sqrt(i) * math.sin(i)

    elapsed = time.perf_counter() - start_time

    return {
        "workload": "cpu-intensive",
        "iterations": iterations,
        "result": round(result, 4),
        "elapsed_seconds": round(elapsed, 4)
    }
