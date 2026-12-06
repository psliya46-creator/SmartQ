
# ==========================================================
# SMARTQ SUPERMARKET WALKING MAP
# Expanded 12-category supermarket layout
# BFS calculates the shortest route to each shelf.
# ==========================================================

supermarket_map = {

    # ENTRANCE
    "entrance": ["aisle1"],

    # MAIN AISLES
    "aisle1": [
        "entrance", "aisle2", "aisle4",
        "bread_shelf", "cake_shelf", "bun_shelf"
    ],

    "aisle2": [
        "aisle1", "aisle3", "aisle5",
        "biscuits_shelf", "chips_shelf",
        "chocolate_shelf", "snacks_shelf"
    ],

    "aisle3": [
        "aisle2", "aisle7",
        "milk_shelf", "curd_shelf",
        "cheese_shelf", "butter_shelf",
        "paneer_shelf"
    ],

    "aisle4": [
        "aisle1", "aisle5",
        "fruits_shelf", "vegetables_shelf"
    ],

    "aisle5": [
        "aisle4", "aisle6", "aisle2",
        "rice_shelf", "grains_shelf",
        "pulses_shelf"
    ],

    "aisle6": [
        "aisle5", "aisle7",
        "beverages_shelf", "tea_coffee_shelf",
        "oils_shelf", "spices_shelf",
        "cooking_essentials_shelf"
    ],

    "aisle7": [
        "aisle3", "aisle6", "checkout",
        "shampoo_shelf", "skincare_shelf",
        "oral_care_shelf", "household_shelf",
        "cleaning_shelf", "frozen_shelf",
        "ready_to_eat_shelf"
    ],

    # AISLE 1 - BAKERY
    "bread_shelf": ["aisle1"],
    "cake_shelf": ["aisle1"],
    "bun_shelf": ["aisle1"],

    # AISLE 2 - SNACKS
    "biscuits_shelf": ["aisle2"],
    "chips_shelf": ["aisle2"],
    "chocolate_shelf": ["aisle2"],
    "snacks_shelf": ["aisle2"],

    # AISLE 3 - DAIRY
    "milk_shelf": ["aisle3"],
    "curd_shelf": ["aisle3"],
    "cheese_shelf": ["aisle3"],
    "butter_shelf": ["aisle3"],
    "paneer_shelf": ["aisle3"],

    # AISLE 4 - FRUITS AND VEGETABLES
    "fruits_shelf": ["aisle4"],
    "vegetables_shelf": ["aisle4"],

    # AISLE 5 - RICE, GRAINS AND PULSES
    "rice_shelf": ["aisle5"],
    "grains_shelf": ["aisle5"],
    "pulses_shelf": ["aisle5"],

    # AISLE 6 - BEVERAGES AND COOKING ESSENTIALS
    "beverages_shelf": ["aisle6"],
    "tea_coffee_shelf": ["aisle6"],
    "oils_shelf": ["aisle6"],
    "spices_shelf": ["aisle6"],
    "cooking_essentials_shelf": ["aisle6"],

    # AISLE 7 - PERSONAL CARE, HOUSEHOLD AND FROZEN
    "shampoo_shelf": ["aisle7"],
    "skincare_shelf": ["aisle7"],
    "oral_care_shelf": ["aisle7"],
    "household_shelf": ["aisle7"],
    "cleaning_shelf": ["aisle7"],
    "frozen_shelf": ["aisle7"],
    "ready_to_eat_shelf": ["aisle7"],

    # CHECKOUT
    "checkout": ["aisle7"]
}
