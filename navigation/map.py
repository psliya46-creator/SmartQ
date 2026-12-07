
# ==========================================================
# SMARTQ SUPERMARKET WALKING MAP
# 7 parallel aisles + 3 cross-corridors
# No aisle-middle nodes
#
# Every product shelf is accessible from BOTH
# the front and rear of its aisle.
#
# All distances are estimates, not actual measurements.
# ==========================================================

supermarket_map = {}
supermarket_distances = {}


def add_location(name):
    if name not in supermarket_map:
        supermarket_map[name] = []


def add_connection(location_a, location_b, distance):
    add_location(location_a)
    add_location(location_b)

    if location_b not in supermarket_map[location_a]:
        supermarket_map[location_a].append(location_b)

    if location_a not in supermarket_map[location_b]:
        supermarket_map[location_b].append(location_a)

    key = tuple(sorted((location_a, location_b)))
    supermarket_distances[key] = float(distance)


# ----------------------------------------------------------
# 1. ENTRANCE AND CHECKOUT
# ----------------------------------------------------------

add_location("entrance")
add_location("checkout")


# ----------------------------------------------------------
# 2. SEVEN AISLES - FRONT AND REAR ONLY
# ----------------------------------------------------------

for aisle_number in range(1, 8):
    front = f"aisle{aisle_number}_front"
    rear = f"aisle{aisle_number}_rear"

    add_location(front)
    add_location(rear)

    # Direct walking path through the aisle
    add_connection(front, rear, 16.0)


# ----------------------------------------------------------
# 3. THREE CROSS-CORRIDORS
# ----------------------------------------------------------

for aisle_number in range(1, 8):
    front_cross = f"front_cross_{aisle_number}"
    middle_cross = f"middle_cross_{aisle_number}"
    rear_cross = f"rear_cross_{aisle_number}"

    front = f"aisle{aisle_number}_front"
    rear = f"aisle{aisle_number}_rear"

    add_location(front_cross)
    add_location(middle_cross)
    add_location(rear_cross)

    add_connection(front_cross, front, 2.0)

    # Middle cross-corridor access
    add_connection(middle_cross, front, 10.0)
    add_connection(middle_cross, rear, 10.0)

    add_connection(rear_cross, rear, 2.0)


# ----------------------------------------------------------
# 4. CONNECT NEIGHBOURING AISLES
# ----------------------------------------------------------

for aisle_number in range(1, 7):
    next_aisle = aisle_number + 1

    add_connection(
        f"front_cross_{aisle_number}",
        f"front_cross_{next_aisle}",
        8.0
    )

    add_connection(
        f"middle_cross_{aisle_number}",
        f"middle_cross_{next_aisle}",
        8.0
    )

    add_connection(
        f"rear_cross_{aisle_number}",
        f"rear_cross_{next_aisle}",
        8.0
    )


# ----------------------------------------------------------
# 5. OUTSIDE PERIMETER CONNECTIONS
# ----------------------------------------------------------

add_connection("rear_cross_1", "front_cross_1", 15.0)
add_connection("rear_cross_7", "front_cross_7", 15.0)


# ----------------------------------------------------------
# 6. ENTRANCE AND CHECKOUT CONNECTIONS
# ----------------------------------------------------------

add_connection("entrance", "front_cross_4", 5.0)
add_connection("checkout", "rear_cross_4", 5.0)


# ----------------------------------------------------------
# 7. PRODUCT SHELF DESTINATIONS
# ----------------------------------------------------------
# Each shelf connects to BOTH aisle ends.
# Dijkstra chooses the lower-cost route.
#
# Shelf distances are estimated equally from both ends.
# Adjust these values later if actual shelf positions
# are measured.
# ----------------------------------------------------------

shelf_connections = {

    # Aisle 1 - Bakery
    "bread_shelf": (1, 3.0),
    "cake_shelf": (1, 4.0),
    "bun_shelf": (1, 5.0),

    # Aisle 2 - Snacks
    "biscuits_shelf": (2, 3.0),
    "chips_shelf": (2, 4.0),
    "chocolate_shelf": (2, 5.0),
    "snacks_shelf": (2, 6.0),

    # Aisle 3 - Dairy
    "milk_shelf": (3, 3.0),
    "curd_shelf": (3, 4.0),
    "cheese_shelf": (3, 5.0),
    "butter_shelf": (3, 6.0),
    "paneer_shelf": (3, 7.0),

    # Aisle 4 - Fruits and Vegetables
    "fruits_shelf": (4, 3.0),
    "vegetables_shelf": (4, 4.0),

    # Aisle 5 - Rice, Grains and Pulses
    "rice_shelf": (5, 3.0),
    "grains_shelf": (5, 4.0),
    "pulses_shelf": (5, 5.0),

    # Aisle 6 - Beverages and Cooking Essentials
    "beverages_shelf": (6, 3.0),
    "tea_coffee_shelf": (6, 4.0),
    "oils_shelf": (6, 5.0),
    "spices_shelf": (6, 6.0),
    "cooking_essentials_shelf": (6, 7.0),

    # Aisle 7 - Personal Care, Household and Frozen
    "shampoo_shelf": (7, 3.0),
    "skincare_shelf": (7, 4.0),
    "oral_care_shelf": (7, 5.0),
    "household_shelf": (7, 6.0),
    "cleaning_shelf": (7, 7.0),
    "frozen_shelf": (7, 8.0),
    "ready_to_eat_shelf": (7, 9.0),
}


for shelf, (aisle_number, distance) in shelf_connections.items():

    front = f"aisle{aisle_number}_front"
    rear = f"aisle{aisle_number}_rear"
    middle_cross = f"middle_cross_{aisle_number}"

    # Direct access from all three positions
    add_connection(shelf, front, distance)
    add_connection(shelf, rear, distance)
    add_connection(shelf, middle_cross, distance)

# ----------------------------------------------------------
# 8. DISTANCE LOOKUP
# ----------------------------------------------------------

def get_distance(location_a, location_b):
    key = tuple(sorted((location_a, location_b)))

    if key not in supermarket_distances:
        raise ValueError(
            f"Distance not defined between "
            f"{location_a} and {location_b}"
        )

    return supermarket_distances[key]
