import time
from concurrent.futures import ProcessPoolExecutor

TASK_COUNT = 4
ITERATIONS_PER_TASK = 5_000_000

def cpu_task(iterations):
    total = 0
    for i in range(iterations):
        total += i * i
    return total

if __name__ == "__main__":
    start = time.perf_counter()

    with ProcessPoolExecutor(max_workers=TASK_COUNT) as executor:
        task_inputs = [ITERATIONS_PER_TASK] * TASK_COUNT
        results = list(executor.map(cpu_task, task_inputs))

    elapsed_time = time.perf_counter() - start
    print(f"Multi process: {elapsed_time:.4f}s")
    print(f"Checksum: {sum(results)}")