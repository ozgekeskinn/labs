from algorithms.fcfs import fcfs_scheduling
from algorithms.sjf import sjf_scheduling
from algorithms.round_robin import round_robin_scheduling

def read_integer(prompt, minimum=0):
    while True:
        try:
            value = int(input(prompt))
            if value < minimum:
                print(f"Error: Value must be at least {minimum}.")
                continue
            return value
        except ValueError:
            print("Error: Please enter a valid integer.")

def read_process_id(used_pids):
    while True:
        pid = input("Process ID: ").strip()
        if not pid:
            print("Error: Process ID cannot be empty.")
            continue
        if pid in used_pids:
            print("Error: Process ID already exists.")
            continue
        used_pids.add(pid)
        return pid

def display_results(algorithm_name, results):
    print(f"\n===== {algorithm_name} RESULTS =====")
    for process in results:
        print(
            f"{process['pid']} | "
            f"CT: {process['completion_time']} | "
            f"TAT: {process['turnaround_time']} | "
            f"WT: {process['waiting_time']}"
        )

    average_waiting_time = sum(p["waiting_time"] for p in results) / len(results)

    average_turnaround_time = sum(p["turnaround_time"] for p in results) / len(results)

    print(f"\nAverage Waiting Time: {average_waiting_time:.2f}")
    print(f"Average Turnaround Time: {average_turnaround_time:.2f}")
    
processes = []
used_pids = set()
process_count = read_integer("How many processes? ",minimum=1)

for i in range(process_count):
    print(f"\nProcess {i + 1}")
    pid = read_process_id(used_pids)
    arrival_time = read_integer("Arrival Time: ", minimum=0)
    burst_time = read_integer("Burst Time: ", minimum=1)
    process = {
        "pid": pid,
        "arrival_time": arrival_time,
        "burst_time": burst_time
    }
    processes.append(process)

print("\n===== PROCESS LIST =====")
for process in processes:
    print(process)

# FCFS
fcfs_results = fcfs_scheduling(processes)
display_results("FCFS", fcfs_results)

# SJF
sjf_results = sjf_scheduling(processes)
display_results("SJF", sjf_results)

# Round Robin
quantum = read_integer("\nEnter Time Quantum: ", minimum=1)
rr_results = round_robin_scheduling(processes, quantum)
display_results("ROUND ROBIN", rr_results)
