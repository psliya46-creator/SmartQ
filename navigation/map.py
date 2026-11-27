# ==========================================================
# SMARTQ SUPERMARKET WALKING MAP
# ==========================================================
#
# Each node represents a location that the customer can
# actually walk through.
#
# BFS uses this graph to calculate the shortest route.
#
# ==========================================================


supermarket_map = {

    # ------------------------------------------------------
    # ENTRANCE
    # ------------------------------------------------------

    "entrance": [
        "aisle1"
    ],


    # ------------------------------------------------------
    # TOP ROW
    # ------------------------------------------------------

    "aisle1": [
        "entrance",
        "aisle2",
        "aisle4"
    ],


    "aisle2": [
        "aisle1",
        "aisle3",
        "aisle5"
    ],


    "aisle3": [
        "aisle2",
        "aisle7"
    ],


    # ------------------------------------------------------
    # LOWER ROW
    # ------------------------------------------------------

    "aisle4": [
        "aisle1",
        "aisle5"
    ],


    "aisle5": [
        "aisle4",
        "aisle6",
        "aisle2"
    ],


    "aisle6": [
        "aisle5",
        "aisle7"
    ],


    "aisle7": [
        "aisle3",
        "aisle6",
        "checkout"
    ],


    # ------------------------------------------------------
    # CHECKOUT
    # ------------------------------------------------------

    "checkout": [
        "aisle7"
    ]
}