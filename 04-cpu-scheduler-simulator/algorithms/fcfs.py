def fcfs_scheduling(processes):
    sorted_processes = sorted(processes,key=lambda p: p["arrival_time"])
    current_time = 0
    results = []

    for process in sorted_processes:
        arrival_time = process["arrival_time"]
        burst_time = process["burst_time"]
        start_time = max(current_time, arrival_time)

        completion_time = start_time + burst_time
        turnaround_time = completion_time - arrival_time
        waiting_time = turnaround_time - burst_time

        results.append({
            "pid": process["pid"],
            "arrival_time": arrival_time,
            "burst_time": burst_time,
            "start_time": start_time,
            "completion_time": completion_time,
            "turnaround_time": turnaround_time,
            "waiting_time": waiting_time
        })
        current_time = completion_time
    return results