# ==========================================================
# SMARTQ PRODUCT DATABASE
# ==========================================================

products = {

    "milk": {
        "name": "Milk",
        "category": "Dairy",
        "aisle": 3,
        "section": "B"
    },

    "bread": {
        "name": "Bread",
        "category": "Bakery",
        "aisle": 1,
        "section": "A"
    },

    "rice": {
        "name": "Rice",
        "category": "Grains",
        "aisle": 5,
        "section": "C"
    },

    "biscuits": {
        "name": "Biscuits",
        "category": "Snacks",
        "aisle": 2,
        "section": "A"
    },

    "shampoo": {
        "name": "Shampoo",
        "category": "Personal Care",
        "aisle": 7,
        "section": "B"
    }

}


# ==========================================================
# SEARCH PRODUCT
# ==========================================================

def search_product(product_name):

    if not product_name:
        return None

    product_name = (
        product_name
        .lower()
        .strip()
    )

    return products.get(product_name)