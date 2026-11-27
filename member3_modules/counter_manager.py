
# SMARTQ - MEMBER 3 COUNTER MANAGER

MAX_CUSTOMERS = 10


# 1. Waiting Time Calculation
def calculate_waiting_time(customers_ahead, service_time):
    if not isinstance(customers_ahead, int) or customers_ahead < 0:
        raise ValueError("Customers ahead cannot be negative.")

    if not isinstance(service_time, int) or service_time <= 0:
        raise ValueError("Service time must be positive.")

    return customers_ahead * service_time


# 2. Intelligent Counter Allocation
def recommend_counter(counters):
    if not counters:
        raise ValueError("At least one counter is required.")

    best_counter = None
    minimum_wait = float("inf")

    for counter in counters:
        customers = counter["customers"]
        service_time = counter["service_time"]
        counter_id = counter["counter_id"]

        if customers < 0 or service_time <= 0:
            raise ValueError("Invalid counter details.")

        waiting = customers * service_time

        if waiting < minimum_wait:
            minimum_wait = waiting
            best_counter = counter_id

    return best_counter, minimum_wait


# 3. FCFS Scheduling
def fcfs(burst_times):
    if not burst_times or len(burst_times) > MAX_CUSTOMERS:
        raise ValueError("Enter 1 to 10 customers.")

    if any(not isinstance(x, int) or x <= 0 for x in burst_times):
        raise ValueError("Billing times must be positive integers.")

    waiting = [0] * len(burst_times)

    for i in range(1, len(burst_times)):
        waiting[i] = waiting[i - 1] + burst_times[i - 1]

    return waiting


# 4. SJF Scheduling
def sjf(burst_times):
    if not burst_times or len(burst_times) > MAX_CUSTOMERS:
        raise ValueError("Enter 1 to 10 customers.")

    if any(not isinstance(x, int) or x <= 0 for x in burst_times):
        raise ValueError("Billing times must be positive integers.")

    customers = list(enumerate(burst_times, start=1))
    customers.sort(key=lambda x: x[1])

    waiting = 0
    result = []

    for customer, burst in customers:
        result.append((customer, burst, waiting))
        waiting += burst

    return result


# 5. Round Robin Scheduling
def round_robin(burst_times, quantum):
    if not burst_times or len(burst_times) > MAX_CUSTOMERS:
        raise ValueError("Enter 1 to 10 customers.")

    if any(not isinstance(x, int) or x <= 0 for x in burst_times):
        raise ValueError("Billing times must be positive integers.")

    if not isinstance(quantum, int) or quantum <= 0:
        raise ValueError("Time quantum must be positive.")

    remaining = burst_times.copy()
    completion = [0] * len(burst_times)
    current_time = 0

    while any(x > 0 for x in remaining):
        for i in range(len(remaining)):
            if remaining[i] > 0:
                if remaining[i] > quantum:
                    current_time += quantum
                    remaining[i] -= quantum
                else:
                    current_time += remaining[i]
                    remaining[i] = 0
                    completion[i] = current_time

    waiting = [
        completion[i] - burst_times[i]
        for i in range(len(burst_times))
    ]

    return waiting


# SAMPLE TESTING
if __name__ == "__main__":

    print("===== SMARTQ COUNTER MANAGER =====")

    print("\n1. Waiting Time")
    print(calculate_waiting_time(4, 5), "minutes")

    counters = [
        {"counter_id": 1, "customers": 5, "service_time": 4},
        {"counter_id": 2, "customers": 4, "service_time": 5},
        {"counter_id": 3, "customers": 2, "service_time": 3}
    ]

    print("\n2. Counter Recommendation")
    print(recommend_counter(counters))

    times = [5, 3, 4]

    print("\n3. FCFS")
    print(fcfs(times))

    print("\n4. SJF")
    print(sjf(times))

    print("\n5. Round Robin")
    print(round_robin(times, 2))
