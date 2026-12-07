
# ==========================================================
# SMARTQ REALISTIC SUPERMARKET WALKING MAP
# 7 parallel aisles + 3 cross-corridors
# + 2 outside perimeter walking connections
#
# Weighted graph for Dijkstra's shortest path algorithm.
# All distances are ESTIMATES, not actual measurements.
# Existing product shelf destination names are preserved.
# ==========================================================

supermarket_map = {}
supermarket_distances = {}


def add_location(name):
    """Add a location to the walking network."""
    if name not in supermarket_map:
        supermarket_map[name] = []


def add_connection(location_a, location_b, distance):
    """Create a bidirectional walking connection."""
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
# 2. SEVEN PARALLEL AISLES
# ----------------------------------------------------------

for aisle_number in range(1, 8):

    aisle = f"aisle{aisle_number}"
    front = f"{aisle}_front"
    rear = f"{aisle}_rear"

    add_location(aisle)
    add_location(front)
    add_location(rear)

    # Walking along each aisle
    add_connection(front, aisle, 8.0)
    add_connection(aisle, rear, 8.0)


# ----------------------------------------------------------
# 3. THREE CROSS-CORRIDORS
# ----------------------------------------------------------

for aisle_number in range(1, 8):

    front_cross = f"front_cross_{aisle_number}"
    middle_cross = f"middle_cross_{aisle_number}"
    rear_cross = f"rear_cross_{aisle_number}"

    add_location(front_cross)
    add_location(middle_cross)
    add_location(rear_cross)

    add_connection(
        front_cross,
        f"aisle{aisle_number}_front",
        2.0
    )

    add_connection(
        middle_cross,
        f"aisle{aisle_number}",
        2.0
    )

    add_connection(
        rear_cross,
        f"aisle{aisle_number}_rear",
        2.0
    )


# Connect neighbouring aisles through cross-corridors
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
# 4. OUTSIDE PERIMETER WALKING CONNECTIONS
#
# These represent walking paths around the two outer ends
# of the parallel aisle layout.
#
# Estimated distance: 8 metres per perimeter connection.
# ----------------------------------------------------------

# Left outside perimeter
add_connection(
    "rear_cross_1",
    "front_cross_1",
    15.0
)

# Right outside perimeter
add_connection(
    "rear_cross_7",
    "front_cross_7",
    15.0
)


# ----------------------------------------------------------
# 5. ENTRANCE AND CHECKOUT
# ----------------------------------------------------------

add_connection("entrance", "front_cross_4", 5.0)
add_connection("checkout", "rear_cross_4", 5.0)


# ----------------------------------------------------------
# 6. PRODUCT SHELF DESTINATIONS
# ----------------------------------------------------------

shelf_connections = {

    # Aisle 1 - Bakery
    "bread_shelf": ("aisle1_front", 3.0),
    "cake_shelf": ("aisle1_front", 4.0),
    "bun_shelf": ("aisle1_front", 5.0),

    # Aisle 2 - Snacks
    "biscuits_shelf": ("aisle2_front", 3.0),
    "chips_shelf": ("aisle2_front", 4.0),
    "chocolate_shelf": ("aisle2_front", 5.0),
    "snacks_shelf": ("aisle2_front", 6.0),

    # Aisle 3 - Dairy
    "milk_shelf": ("aisle3_front", 3.0),
    "curd_shelf": ("aisle3_front", 4.0),
    "cheese_shelf": ("aisle3_front", 5.0),
    "butter_shelf": ("aisle3_front", 6.0),
    "paneer_shelf": ("aisle3_front", 7.0),

    # Aisle 4 - Fruits and Vegetables
    "fruits_shelf": ("aisle4_front", 3.0),
    "vegetables_shelf": ("aisle4_front", 4.0),

    # Aisle 5 - Rice, Grains and Pulses
    "rice_shelf": ("aisle5_front", 3.0),
    "grains_shelf": ("aisle5_front", 4.0),
    "pulses_shelf": ("aisle5_front", 5.0),

    # Aisle 6 - Beverages and Cooking Essentials
    "beverages_shelf": ("aisle6_front", 3.0),
    "tea_coffee_shelf": ("aisle6_front", 4.0),
    "oils_shelf": ("aisle6_front", 5.0),
    "spices_shelf": ("aisle6_front", 6.0),
    "cooking_essentials_shelf": ("aisle6_front", 7.0),

    # Aisle 7 - Personal Care, Household and Frozen
    "shampoo_shelf": ("aisle7_front", 3.0),
    "skincare_shelf": ("aisle7_front", 4.0),
    "oral_care_shelf": ("aisle7_front", 5.0),
    "household_shelf": ("aisle7_front", 6.0),
    "cleaning_shelf": ("aisle7_front", 7.0),
    "frozen_shelf": ("aisle7_front", 8.0),
    "ready_to_eat_shelf": ("aisle7_front", 9.0),
}

for shelf, (aisle, distance) in shelf_connections.items():
    add_connection(shelf, aisle, distance)


# ----------------------------------------------------------
# 7. DISTANCE LOOKUP
# ----------------------------------------------------------

def get_distance(location_a, location_b):
    """
    Return estimated walking distance in metres
    between two directly connected locations.
    """

    key = tuple(sorted((location_a, location_b)))

    if key not in supermarket_distances:
        raise ValueError(
            f"Distance not defined between "
            f"{location_a} and {location_b}"
        )

    return supermarket_distances[key]
