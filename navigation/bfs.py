from .map import supermarket_map


def bfs(start, destination):

    # Check whether the starting location exists
    if start not in supermarket_map:
        raise ValueError("Unknown start location")

    # Check whether the destination exists
    if destination not in supermarket_map:
        raise ValueError("Unknown destination")

    # Queue for BFS
    queue = [start]

    # Keep track of locations we have already visited
    visited = {start}

    # Remember where each location came from
    parent = {
        start: None
    }

    # -------------------------
    # BFS SEARCH
    # -------------------------

    while queue:

        current = queue.pop(0)

        # We reached the product
        if current == destination:
            break

        # Look at all connected locations
        for neighbour in supermarket_map[current]:

            if neighbour not in visited:

                visited.add(neighbour)

                parent[neighbour] = current

                queue.append(neighbour)

    # If destination was never reached
    if destination not in parent:
        raise ValueError("No route found")

    # -------------------------
    # BUILD THE ROUTE
    # -------------------------

    route = []

    current = destination

    while current is not None:

        route.append(current)

        current = parent[current]

    # We built it backwards,
    # so reverse it
    route.reverse()

    return route