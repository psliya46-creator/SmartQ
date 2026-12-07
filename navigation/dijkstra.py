
# ==========================================================
# SMARTQ - DIJKSTRA SHORTEST PATH ALGORITHM
# Calculates the minimum estimated walking distance.
# ==========================================================

import heapq

from .map import supermarket_map, get_distance


def dijkstra_with_distance(start, destination):

    if start not in supermarket_map:
        raise ValueError(f"Unknown start location: {start}")

    if destination not in supermarket_map:
        raise ValueError(f"Unknown destination: {destination}")

    # Distance from start to every location
    distances = {node: float("inf") for node in supermarket_map}
    distances[start] = 0.0

    # Previous location for route reconstruction
    previous = {node: None for node in supermarket_map}

    # Priority queue: (distance, location)
    priority_queue = [(0.0, start)]

    visited = set()

    while priority_queue:

        current_distance, current = heapq.heappop(priority_queue)

        if current in visited:
            continue

        visited.add(current)

        if current == destination:
            break

        for neighbour in supermarket_map[current]:

            if neighbour in visited:
                continue

            edge_distance = get_distance(current, neighbour)

            new_distance = current_distance + edge_distance

            if new_distance < distances[neighbour]:

                distances[neighbour] = new_distance
                previous[neighbour] = current

                heapq.heappush(
                    priority_queue,
                    (new_distance, neighbour)
                )

    if distances[destination] == float("inf"):
        raise ValueError("No route found")

    # Reconstruct shortest route
    route = []
    current = destination

    while current is not None:
        route.append(current)
        current = previous[current]

    route.reverse()

    return route, distances[destination]


def dijkstra(start, destination):
    """
    Return only the route.
    This keeps compatibility with code expecting a list of nodes.
    """

    route, _ = dijkstra_with_distance(start, destination)
    return route
