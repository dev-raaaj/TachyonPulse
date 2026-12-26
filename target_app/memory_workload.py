
import time


def run_memory_workload(
    megabytes: int = 32,
    hold_seconds: int = 3
):
    """
    Allocates memory in chunks, touches the allocated pages,
    and keeps the memory alive temporarily for profiling.
    """

    if not 1 <= megabytes <= 64:
        raise ValueError(
            "Memory allocation must be between 1 and 64 MB"
        )

    if not 0 <= hold_seconds <= 10:
        raise ValueError(
            "Hold duration must be between 0 and 10 seconds"
        )

    start_time = time.perf_counter()

    memory_blocks = []

    # Allocate memory in 1 MB chunks.
    for _ in range(megabytes):
        block = bytearray(1024 * 1024)

        # Touch each memory page to make the allocation observable.
        for position in range(0, len(block), 4096):
            block[position] = 1

        memory_blocks.append(block)

    allocation_time = time.perf_counter() - start_time

    # Keep allocated memory alive for profiling.
    time.sleep(hold_seconds)

    total_time = time.perf_counter() - start_time

    result = {
        "workload": "memory-intensive",
        "allocated_megabytes": megabytes,
        "allocated_bytes": megabytes * 1024 * 1024,
        "allocation_time_seconds": round(allocation_time, 4),
        "total_time_seconds": round(total_time, 4),
        "status": "completed"
    }

    # Release references to allocated memory.
    del memory_blocks

    return result
