from collections import deque
def round_robin_scheduling(processes, quantum):
    if quantum <= 0:
        raise ValueError("Time Quantum must be positive.")
    pending = sorted(
        [
            {
                **p,
                "remaining_time": p["burst_time"],
                "start_time": None
            }
            for p in processes
        ],
        key=lambda p: p["arrival_time"]
    )

    ready_queue = deque()
    results = []
    current_time = 0
    next_index = 0

    while next_index < len(pending) or ready_queue:
        if not ready_queue:
            current_time = max(current_time, pending[next_index]["arrival_time"])

            while (next_index < len(pending) and pending[next_index]["arrival_time"] <= current_time):
                ready_queue.append(pending[next_index])
                next_index += 1

        process = ready_queue.popleft()

        if process["start_time"] is None:
            process["start_time"] = current_time

        execution_time = min(quantum, process["remaining_time"])

        current_time += execution_time
        process["remaining_time"] -= execution_time

        while (next_index < len(pending) and pending[next_index]["arrival_time"] <= current_time):
            ready_queue.append(pending[next_index])
            next_index += 1

        if process["remaining_time"] > 0:
            ready_queue.append(process)

        else:
            completion_time = current_time
            turnaround_time = (completion_time - process["arrival_time"] )
            waiting_time = (turnaround_time - process["burst_time"])

            results.append({
                "pid": process["pid"],
                "arrival_time": process["arrival_time"],
                "burst_time": process["burst_time"],
                "start_time": process["start_time"],
                "completion_time": completion_time,
                "turnaround_time": turnaround_time,
                "waiting_time": waiting_time
            })
    return results
