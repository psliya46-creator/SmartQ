
from datetime import datetime
import time


AVERAGE_BILLING_TIME = 240


def format_timestamp(timestamp):
    """Convert Unix timestamp into readable date and time."""
    return datetime.fromtimestamp(timestamp).strftime(
        "%d-%m-%Y %I:%M:%S %p"
    )


def priority_scheduling(customers, current_time):
    """
    Non-Preemptive Priority Scheduling for one checkout counter.

    Higher calculated_priority means higher priority.
    """

    if not customers:
        return []

    pending = customers.copy()
    results = []
    forecast_start_time = current_time

    while pending:

        # Select customers who are ready at the current time.
        available = [
            customer for customer in pending
            if customer["ready_at"] <= current_time
        ]

        # If nobody is ready, advance to the next arrival.
        if not available:
            current_time = min(
                customer["ready_at"] for customer in pending
            )
            continue

        # Select the highest-priority available customer.
        selected = min(
            available,
            key=lambda customer: (
                -customer["calculated_priority"],
                customer["ready_at"],
                customer["token_id"]
            )
        )

        start_time = current_time
        completion_time = start_time + selected["burst_time"]

        waiting_time = start_time - forecast_start_time
        turnaround_time = completion_time - selected["ready_at"]
        results.append({
            "token_id": selected["token_id"],
            "counter": selected["counter"],
            "priority_score": round(
                selected["calculated_priority"], 2
            ),
            "ready_at": selected["ready_at"],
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
        pending.remove(selected)

    return results


def schedule_from_smartq(token_rows, smartq_metrics):
    """
    Generates independent priority schedules for Counter 1 and Counter 2.
    """

    metrics_by_id = {
        item["token_id"]: item
        for item in smartq_metrics
    }

    customers_by_counter = {
        1: [],
        2: []
    }

    for token in token_rows:

        if (
            token["status"] != "WAITING"
            or token["readiness"] != "READY"
        ):
            continue

        counter = token["counter"]

        if counter not in customers_by_counter:
            continue

        metric = metrics_by_id.get(token["token_id"])

        if not metric:
            continue

        customers_by_counter[counter].append({
            "token_id": token["token_id"],
            "counter": counter,
            "ready_at": token["ready_at"],
            "burst_time": AVERAGE_BILLING_TIME,
            "calculated_priority": metric["calculated_priority"]
        })

    current_time = int(time.time())
    complete_schedule = []

    for counter in (1, 2):

        counter_schedule = priority_scheduling(
            customers_by_counter[counter],
            current_time
        )

        complete_schedule.extend(counter_schedule)

    # Display Counter 1 first, then Counter 2.
    complete_schedule.sort(
        key=lambda item: (
            item["counter"],
            item["start_time"]
        )
    )

    return complete_schedule


if __name__ == "__main__":

    current_time = int(time.time())

    customers = [
        {
            "token_id": 101,
            "counter": 1,
            "ready_at": current_time - 300,
            "burst_time": 240,
            "calculated_priority": 800
        },
        {
            "token_id": 102,
            "counter": 1,
            "ready_at": current_time - 200,
            "burst_time": 240,
            "calculated_priority": 1000
        },
        {
            "token_id": 103,
            "counter": 2,
            "ready_at": current_time - 100,
            "burst_time": 240,
            "calculated_priority": 600
        }
    ]

    print("\nSMARTQ TWO-COUNTER PRIORITY SCHEDULING")
    print("=" * 75)

    for counter in (1, 2):

        counter_customers = [
            customer for customer in customers
            if customer["counter"] == counter
        ]

        schedule = priority_scheduling(
            counter_customers,
            current_time
        )

        print(f"\nCOUNTER {counter}")
        print("-" * 75)

        for index, item in enumerate(schedule, start=1):

            print(f"\nOrder: {index}")
            print(f"Token: T{item['token_id']:03d}")
            print(f"Priority Score: {item['priority_score']}")
            print(f"Start: {item['start_time_readable']}")
            print(f"Completion: {item['completion_time_readable']}")
            print(f"Waiting Time: {item['waiting_time']} seconds")
            print(f"Turnaround Time: {item['turnaround_time']} seconds")

        if schedule:

            average_waiting = sum(
                item["waiting_time"] for item in schedule
            ) / len(schedule)

            print(
                f"\nCounter {counter} Average Waiting Time: "
                f"{average_waiting:.2f} seconds"
            )
