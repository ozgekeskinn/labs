import time

TASK_COUNT = 4
ITERATIONS_PER_TASK = 5_000_000

def cpu_task(iterations):
    total = 0
    for i in range(iterations):
        total += i * i
    return total

if __name__ == "__main__":
    start = time.perf_counter()
    results = []

    for _ in range (TASK_COUNT):
        result = cpu_task(ITERATIONS_PER_TASK)
        results.append(result)

    elapsed_time = time.perf_counter() - start
    
    print(f"Single thread: {elapsed_time:.4f}s")
    print(f"Checksum: {sum(results)}")