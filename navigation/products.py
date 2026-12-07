
# ==========================================================
# SMARTQ PRODUCT DATABASE
# Expanded catalogue: 180 products across 12 categories
# ==========================================================

import re
from urllib.parse import quote
from pathlib import Path


# Each entry: (product name, brand)

catalogue_data = {

    "Dairy": [
        ("Milk", "Amul"), ("Toned Milk", "Nandini"),
        ("Full Cream Milk", "Amul"), ("Skimmed Milk", "Amul"),
        ("Curd", "Nandini"), ("Greek Yogurt", "Epigamia"),
        ("Buttermilk", "Amul"), ("Paneer", "Milky Mist"),
        ("Cheddar Cheese", "Amul"), ("Mozzarella Cheese", "Amul"),
        ("Butter", "Amul"), ("Ghee", "Nandini"),
        ("Fresh Cream", "Amul"), ("Flavoured Yogurt", "Epigamia"),
        ("Cheese Slices", "Amul")
    ],

    "Rice & Grains": [
        ("Basmati Rice", "India Gate"), ("Sona Masoori Rice", "Daawat"),
        ("Brown Rice", "India Gate"), ("Idli Rice", "Local"),
        ("Ponni Rice", "Local"), ("Raw Rice", "Local"),
        ("Boiled Rice", "Local"), ("Wheat", "Local"),
        ("Wheat Flour", "Aashirvaad"), ("Maida", "Fortune"),
        ("Ragi Flour", "MTR"), ("Jowar Flour", "Local"),
        ("Bajra Flour", "Local"), ("Oats", "Quaker"),
        ("Corn Flour", "Weikfield")
    ],

    "Pulses": [
        ("Toor Dal", "Tata Sampann"), ("Moong Dal", "Tata Sampann"),
        ("Masoor Dal", "Tata Sampann"), ("Urad Dal", "Tata Sampann"),
        ("Chana Dal", "Tata Sampann"), ("Kabuli Chana", "Tata Sampann"),
        ("Kala Chana", "Local"), ("Rajma", "Tata Sampann"),
        ("Green Gram", "Local"), ("Black Gram", "Local"),
        ("White Peas", "Local"), ("Dried Green Peas", "Local"),
        ("Horse Gram", "Local"), ("Cowpeas", "Local"),
        ("Mixed Lentils", "Tata Sampann")
    ],

    "Fruits": [
        ("Apple", "Local"), ("Banana", "Local"),
        ("Orange", "Local"), ("Mango", "Local"),
        ("Grapes", "Local"), ("Pomegranate", "Local"),
        ("Papaya", "Local"), ("Watermelon", "Local"),
        ("Pineapple", "Local"), ("Guava", "Local"),
        ("Pear", "Local"), ("Kiwi", "Local"),
        ("Sweet Lime", "Local"), ("Dragon Fruit", "Local"),
        ("Chikoo", "Local")
    ],

    "Vegetables": [
        ("Potato", "Local"), ("Onion", "Local"),
        ("Tomato", "Local"), ("Carrot", "Local"),
        ("Cabbage", "Local"), ("Cauliflower", "Local"),
        ("Brinjal", "Local"), ("Cucumber", "Local"),
        ("Capsicum", "Local"), ("Beans", "Local"),
        ("Green Peas", "Local"), ("Spinach", "Local"),
        ("Ladies Finger", "Local"), ("Bottle Gourd", "Local"),
        ("Pumpkin", "Local"), ("Beetroot", "Local"),
        ("Radish", "Local"), ("Broccoli", "Local"),
        ("Drumstick", "Local"), ("Green Chilli", "Local")
    ],

    "Bakery": [
        ("Bread", "Britannia"), ("Brown Bread", "Harvest Gold"),
        ("Whole Wheat Bread", "Britannia"), ("Milk Bread", "Modern"),
        ("Multigrain Bread", "Harvest Gold"), ("Burger Buns", "Modern"),
        ("Pav Buns", "Britannia"), ("Pizza Base", "Monginis"),
        ("Fruit Cake", "Britannia"), ("Chocolate Cake", "Monginis"),
        ("Cupcakes", "Monginis"), ("Rusk", "Britannia"),
        ("Croissant", "Modern"), ("Donuts", "Monginis"),
        ("Garlic Bread", "Modern")
    ],

    "Snacks": [
        ("Biscuits", "Parle"), ("Good Day Biscuits", "Britannia"),
        ("Marie Biscuits", "Britannia"), ("Cream Biscuits", "Sunfeast"),
        ("Potato Chips", "Lay's"), ("Kurkure", "Kurkure"),
        ("Uncle Chips", "Uncle Chipps"), ("Nachos", "Cornitos"),
        ("Popcorn", "Act II"), ("Bhujia", "Haldiram's"),
        ("Mixture", "Haldiram's"), ("Peanuts", "Local"),
        ("Cashews", "Local"), ("Almonds", "Local"),
        ("Chocolate Bar", "Cadbury"), ("Candy", "Pulse"),
        ("Chikki", "Haldiram's"), ("Banana Chips", "Local"),
        ("Murukku", "Local"), ("Instant Noodles", "Maggi")
    ],

    "Beverages": [
        ("Mineral Water", "Bisleri"), ("Orange Juice", "Real"),
        ("Mango Juice", "Maaza"), ("Apple Juice", "Real"),
        ("Soft Drink", "Coca-Cola"), ("Lemon Drink", "Limca"),
        ("Energy Drink", "Sting"), ("Green Tea", "Tetley"),
        ("Black Tea", "Tata Tea"), ("Coffee", "Nescafe"),
        ("Filter Coffee", "Cothas"), ("Cold Coffee", "Nescafe"),
        ("Coconut Water", "Paper Boat"), ("Lassi", "Amul"),
        ("Flavoured Milk", "Amul")
    ],

    "Cooking Essentials": [
        ("Sunflower Oil", "Fortune"), ("Groundnut Oil", "Saffola"),
        ("Coconut Oil", "Parachute"), ("Mustard Oil", "Fortune"),
        ("Olive Oil", "Figaro"), ("Salt", "Tata Salt"),
        ("Sugar", "Madhur"), ("Jaggery", "Local"),
        ("Turmeric Powder", "Everest"), ("Chilli Powder", "Everest"),
        ("Coriander Powder", "MDH"), ("Garam Masala", "MDH"),
        ("Black Pepper", "Everest"), ("Cumin Seeds", "Tata Sampann"),
        ("Vinegar", "Weikfield")
    ],

    "Personal Care": [
        ("Shampoo", "Dove"), ("Conditioner", "Dove"),
        ("Hair Oil", "Parachute"), ("Toothpaste", "Colgate"),
        ("Toothbrush", "Oral-B"), ("Bath Soap", "Dove"),
        ("Handwash", "Dettol"), ("Face Wash", "Himalaya"),
        ("Moisturizer", "Nivea"), ("Sunscreen", "Lakme"),
        ("Body Lotion", "Vaseline"), ("Deodorant", "Nivea"),
        ("Shaving Cream", "Gillette"), ("Talcum Powder", "Ponds"),
        ("Sanitary Pads", "Whisper")
    ],

    "Household": [
        ("Detergent Powder", "Surf Excel"),
        ("Detergent Liquid", "Surf Excel"),
        ("Dishwash Liquid", "Vim"),
        ("Dishwash Bar", "Vim"),
        ("Floor Cleaner", "Lizol"),
        ("Toilet Cleaner", "Harpic"),
        ("Phenyl", "Lizol"),
        ("Garbage Bags", "Local"),
        ("Tissues", "Origami"),
        ("Kitchen Towels", "Origami")
    ],

    "Frozen & Ready-to-eat": [
        ("Frozen Peas", "Safal"),
        ("Frozen Corn", "Safal"),
        ("Frozen French Fries", "McCain"),
        ("Frozen Nuggets", "McCain"),
        ("Frozen Paratha", "ITC"),
        ("Frozen Samosa", "ITC"),
        ("Ready-to-eat Poha", "MTR"),
        ("Ready-to-eat Upma", "MTR"),
        ("Ready-to-eat Paneer Curry", "MTR"),
        ("Ready-to-eat Dal", "MTR")
    ]
}


# ==========================================================
# CATEGORY LOCATION DETAILS
# ==========================================================

category_locations = {
    "Dairy": (3, "milk_shelf", "🥛"),
    "Rice & Grains": (5, "grains_shelf", "🌾"),
    "Pulses": (5, "pulses_shelf", "🫘"),
    "Fruits": (4, "fruits_shelf", "🍎"),
    "Vegetables": (4, "vegetables_shelf", "🥕"),
    "Bakery": (1, "bread_shelf", "🍞"),
    "Snacks": (2, "snacks_shelf", "🍿"),
    "Beverages": (6, "beverages_shelf", "🧃"),
    "Cooking Essentials": (6, "cooking_essentials_shelf", "🧂"),
    "Personal Care": (7, "shampoo_shelf", "🧴"),
    "Household": (7, "household_shelf", "🧹"),
    "Frozen & Ready-to-eat": (7, "frozen_shelf", "🧊")
}


# ==========================================================
# SHELF OPTIONS
# ==========================================================

shelf_options = {
    "Dairy": [
        "milk_shelf", "curd_shelf", "cheese_shelf",
        "butter_shelf", "paneer_shelf"
    ],
    "Bakery": [
        "bread_shelf", "cake_shelf", "bun_shelf"
    ],
    "Snacks": [
        "biscuits_shelf", "chips_shelf",
        "chocolate_shelf", "snacks_shelf"
    ],
    "Beverages": [
        "beverages_shelf", "tea_coffee_shelf"
    ],
    "Cooking Essentials": [
        "oils_shelf", "spices_shelf",
        "cooking_essentials_shelf"
    ],
    "Personal Care": [
        "shampoo_shelf", "skincare_shelf",
        "oral_care_shelf"
    ],
    "Household": [
        "household_shelf", "cleaning_shelf"
    ],
    "Frozen & Ready-to-eat": [
        "frozen_shelf", "ready_to_eat_shelf"
    ]
}


# ==========================================================
# BUILD PRODUCT DATABASE
# ==========================================================

products = {}

for category, items in catalogue_data.items():

    aisle, destination, icon = category_locations[category]

    for index, (name, brand) in enumerate(items):

        slug = re.sub(
            r"[^a-z0-9]+", "_", name.lower()
        ).strip("_")

        destinations = shelf_options.get(category, [destination])

        # Tea and coffee products go to the Tea & Coffee shelf.
        if category == "Beverages" and name in {
            "Green Tea",
            "Black Tea",
            "Coffee",
            "Filter Coffee",
            "Cold Coffee"
        }:
            product_destination = "tea_coffee_shelf"

        # Frozen products go to the Frozen shelf.
        elif category == "Frozen & Ready-to-eat" and slug.startswith("frozen_"):
            product_destination = "frozen_shelf"

        # Ready-to-eat products go to the Ready-to-eat shelf.
        elif category == "Frozen & Ready-to-eat" and slug.startswith("ready_to_eat_"):
            product_destination = "ready_to_eat_shelf"

        # All other products retain their existing shelf assignment.
        else:
            product_destination = destinations[index % len(destinations)]

        product_number = len(products) + 1

        image_url = (
            f"https://loremflickr.com/500/400/"
            f"{quote(name)}"
            f"?lock={product_number}"
        )

        products[slug] = {
            "name": name,
            "brand": brand,
            "category": category,
            "aisle": aisle,
            "section": chr(65 + (index % 5)),
            "destination": product_destination,
            "image": image_url,
            "icon": icon
        }


# ==========================================================
# SEARCH PRODUCT BY NAME OR BRAND
# ==========================================================

def search_product(product_name):

    if not product_name:
        return None

    query = product_name.lower().strip()

    # Exact slug match
    if query in products:
        return products[query]

    # Exact product name match
    for product in products.values():
        if product["name"].lower() == query:
            return product

    # Product name or brand partial match
    for product in products.values():
        if (
            query in product["name"].lower()
            or query in product["brand"].lower()
        ):
            return product

    return None


# ==========================================================
# SMARTQ LOCAL PRODUCT IMAGES
# ==========================================================

_image_dir = (
    Path(__file__).resolve().parent.parent
    / "static" / "product_images"
)

_image_extensions = (".jpg", ".jpeg", ".png", ".webp")

for product in products.values():

    product_name = product.get("name", "")

    product_slug = re.sub(
        r"[^a-z0-9]+", "_", product_name.lower()
    ).strip("_")

    # Keep the original image URL as fallback.
    existing_image = product.get("image", "")

    # Prefer verified local product images.
    product["image"] = ""

    for extension in _image_extensions:

        local_image = _image_dir / f"{product_slug}{extension}"

        if local_image.is_file():

            product["image"] = (
                f"/static/product_images/{product_slug}{extension}"
            )

            break

    # Use the original image URL if no local image exists.
    if not product["image"] and existing_image:
        product["image"] = existing_image


# ==========================================================
# END OF SMARTQ PRODUCT DATABASE
# ==========================================================
