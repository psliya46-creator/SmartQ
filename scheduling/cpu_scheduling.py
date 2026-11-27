
from datetime import datetime


def format_timestamp(timestamp):
    """Convert Unix timestamp into readable date and time."""
    return datetime.fromtimestamp(timestamp).strftime(
        "%d-%m-%Y %I:%M:%S %p"
    )


def priority_scheduling(customers):
    """
    Non-Preemptive Priority Scheduling.

    Higher calculated_priority means higher priority.
    """

    if not customers:
        return []

    sorted_customers = sorted(
        customers,
        key=lambda customer: (
            -customer["calculated_priority"],
            customer["ready_at"],
            customer["token_id"]
        )
    )

    current_time = 0
    results = []

    for customer in sorted_customers:

        start_time = max(
            current_time,
            customer["ready_at"]
        )

        completion_time = (
            start_time + customer["burst_time"]
        )

        waiting_time = (
            start_time - customer["ready_at"]
        )

        turnaround_time = (
            completion_time - customer["ready_at"]
        )

        results.append({
            "token_id": customer["token_id"],
            "priority_score": round(
                customer["calculated_priority"], 2
            ),
            "ready_at": customer["ready_at"],
            "start_time": start_time,
            "completion_time": completion_time,
            "start_time_readable": format_timestamp(start_time),
            "completion_time_readable": format_timestamp(
                completion_time
            ),
            "waiting_time": waiting_time,
            "turnaround_time": turnaround_time
        })

        current_time = completion_time

    return results


def schedule_from_smartq(token_rows, smartq_metrics):
    """
    Connects SmartQ C-engine priority results
    to the Python CPU scheduling demonstration.
    """

    metrics_by_id = {
        item["token_id"]: item
        for item in smartq_metrics
    }

    customers = []

    for token in token_rows:

        token_id = token["token_id"]

        if (
            token["status"] != "WAITING"
            or token["readiness"] != "READY"
        ):
            continue

        metric = metrics_by_id.get(token_id)

        if not metric:
            continue

        customers.append({
            "token_id": token_id,
            "ready_at": token["ready_at"],
            "burst_time": 240,
            "calculated_priority": metric["calculated_priority"]
        })

    return priority_scheduling(customers)


if __name__ == "__main__":

    customers = [
        {
            "token_id": 101,
            "ready_at": 100,
            "burst_time": 5,
            "calculated_priority": 800
        },
        {
            "token_id": 102,
            "ready_at": 101,
            "burst_time": 3,
            "calculated_priority": 1000
        },
        {
            "token_id": 103,
            "ready_at": 102,
            "burst_time": 4,
            "calculated_priority": 600
        }
    ]

    schedule = priority_scheduling(customers)

    print("\nSMARTQ CPU PRIORITY SCHEDULING")
    print("=" * 75)

    for index, item in enumerate(schedule, start=1):

        print(f"\nScheduling Order: {index}")
        print(f"Token ID: T{item['token_id']:03d}")
        print(f"Priority Score: {item['priority_score']}")
        print(f"Start Time: {item['start_time_readable']}")
        print(
            f"Completion Time: "
            f"{item['completion_time_readable']}"
        )
        print(f"Waiting Time: {item['waiting_time']} seconds")
        print(
            f"Turnaround Time: "
            f"{item['turnaround_time']} seconds"
        )

    if schedule:

        average_waiting = sum(
            item["waiting_time"] for item in schedule
        ) / len(schedule)

        average_turnaround = sum(
            item["turnaround_time"] for item in schedule
        ) / len(schedule)

        print("\n" + "=" * 75)
        print("SCHEDULING SUMMARY")
        print("=" * 75)
        print(f"Total Customers: {len(schedule)}")
        print(f"Average Waiting Time: {average_waiting:.2f} seconds")
        print(
            f"Average Turnaround Time: "
            f"{average_turnaround:.2f} seconds"
        )
