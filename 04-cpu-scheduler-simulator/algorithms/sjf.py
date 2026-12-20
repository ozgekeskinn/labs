def sjf_scheduling(processes):
    remaining = processes.copy()
    results = []
    current_time = 0

    while remaining:
        ready_processes = [
            p for p in remaining
            if p["arrival_time"] <= current_time
        ]

        if not ready_processes:
            current_time = min(p["arrival_time"] for p in remaining)
            continue

        selected = min( ready_processes, key=lambda p: (p["burst_time"], p["arrival_time"]))

        arrival_time = selected["arrival_time"]
        burst_time = selected["burst_time"]

        start_time = current_time
        completion_time = start_time + burst_time
        turnaround_time = completion_time - arrival_time
        waiting_time = turnaround_time - burst_time

        results.append({
            "pid": selected["pid"],
            "arrival_time": arrival_time,
            "burst_time": burst_time,
            "start_time": start_time,
            "completion_time": completion_time,
            "turnaround_time": turnaround_time,
            "waiting_time": waiting_time
        })

        current_time = completion_time
        remaining.remove(selected)
    return results
