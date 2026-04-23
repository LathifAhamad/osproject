def fcfs_scheduling(processes):
    """
    First-Come-First-Serve (FCFS) Scheduling Algorithm.
    Acts as the baseline. Runs at maximum power constantly.
    """
    if not processes:
        return {'schedule': [], 'avg_wt': 0, 'avg_tat': 0, 'total_energy': 0}

    # Sort by arrival time
    processes = sorted(processes, key=lambda x: x['arrival_time'])
    current_time = 0
    schedule = []
    total_energy = 0
    total_wt = 0
    total_tat = 0

    for p in processes:
        if current_time < p['arrival_time']:
            current_time = p['arrival_time']
        
        start_time = current_time
        time_taken = p['burst_time']
        end_time = start_time + time_taken
        power = 10  # Max power in Watts
        energy = time_taken * power
        
        wt = start_time - p['arrival_time']
        tat = end_time - p['arrival_time']
        
        schedule.append({
            'Task': f"P{p['pid']}",
            'Start': start_time,
            'Finish': end_time,
            'Power (W)': power,
            'Energy (J)': energy,
            'Waiting Time': wt,
            'Turnaround Time': tat
        })
        
        current_time = end_time
        total_energy += energy
        total_wt += wt
        total_tat += tat
        
    n = len(processes)
    return {
        'schedule': schedule,
        'avg_wt': total_wt / n,
        'avg_tat': total_tat / n,
        'total_energy': total_energy
    }

def energy_aware_sjf(processes):
    """
    Energy-Aware Shortest Job First (EA-SJF) Scheduling Algorithm.
    Hybrid approach: SJF to minimize wait time, DVFS to minimize energy.
    """
    if not processes:
        return {'schedule': [], 'avg_wt': 0, 'avg_tat': 0, 'total_energy': 0}

    remaining = processes.copy()
    current_time = 0
    schedule = []
    total_energy = 0
    total_wt = 0
    total_tat = 0
    
    while remaining:
        # Get all processes that have arrived
        ready_queue = [p for p in remaining if p['arrival_time'] <= current_time]
        
        if not ready_queue:
            # If no process has arrived, jump to the next arrival time
            next_arrival = min([p['arrival_time'] for p in remaining])
            current_time = next_arrival
            continue
            
        # SJF: Pick the shortest burst time
        ready_queue.sort(key=lambda x: (x['burst_time'], x['arrival_time']))
        p = ready_queue[0]
        
        start_time = current_time
        
        # Dynamic Voltage and Frequency Scaling (DVFS) Logic
        # If there are many processes waiting, run at High Speed (High Power) to clear the queue
        # If queue is small, scale down the CPU to save energy (takes longer but uses less power)
        if len(ready_queue) > 1 or p.get('priority', 0) > 5:
            power = 10  # Max power
            time_taken = p['burst_time']  # Normal execution time
        else:
            power = 4  # Lower power state
            time_taken = p['burst_time'] * 1.5  # Slower execution time
            
        end_time = start_time + time_taken
        energy = time_taken * power
        
        wt = start_time - p['arrival_time']
        tat = end_time - p['arrival_time']
        
        schedule.append({
            'Task': f"P{p['pid']}",
            'Start': start_time,
            'Finish': end_time,
            'Power (W)': power,
            'Energy (J)': energy,
            'Waiting Time': wt,
            'Turnaround Time': tat
        })
        
        current_time = end_time
        total_energy += energy
        total_wt += wt
        total_tat += tat
        
        remaining.remove(p)
        
    n = len(processes)
    return {
        'schedule': schedule,
        'avg_wt': total_wt / n,
        'avg_tat': total_tat / n,
        'total_energy': total_energy
    }
