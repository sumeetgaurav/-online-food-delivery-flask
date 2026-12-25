"""Static catalog data. No database -- this is the entire "backend" state."""

RESTAURANTS = [
    {
        "id": "spice-route",
        "name": "Spice Route",
        "cuisine": "North Indian, Mughlai",
        "rating": 4.4,
        "time": "28-35 min",
        "cost": "₹350 for two",
        "emoji": "🍛",
        "color": "#e23744",
        "image": "card-spice-route.jpg",
        "menu": [
            {"id": "sr1", "name": "Butter Chicken", "price": 320, "veg": False, "emoji": "🍗", "desc": "Creamy tomato gravy, char-grilled chicken."},
            {"id": "sr2", "name": "Paneer Tikka Masala", "price": 280, "veg": True, "emoji": "🧀", "desc": "Smoky paneer in a rich onion-tomato masala."},
            {"id": "sr3", "name": "Dal Makhani", "price": 220, "veg": True, "emoji": "🫘", "desc": "Slow-cooked black lentils, finished with cream."},
            {"id": "sr4", "name": "Garlic Naan", "price": 70, "veg": True, "emoji": "🥖", "desc": "Tandoor-baked bread with roasted garlic."},
            {"id": "sr5", "name": "Chicken Biryani", "price": 300, "veg": False, "emoji": "🍚", "desc": "Fragrant basmati, slow-dum cooked with spices."},
        ],
    },
    {
        "id": "pizza-piazza",
        "name": "Pizza Piazza",
        "cuisine": "Italian, Pizza",
        "rating": 4.2,
        "time": "20-25 min",
        "cost": "₹400 for two",
        "emoji": "🍕",
        "color": "#fc8019",
        "image": "card-pizza-piazza.jpg",
        "menu": [
            {"id": "pp1", "name": "Margherita", "price": 249, "veg": True, "emoji": "🍕", "desc": "Classic tomato, mozzarella and fresh basil."},
            {"id": "pp2", "name": "Pepperoni Feast", "price": 349, "veg": False, "emoji": "🍕", "desc": "Loaded with spicy pepperoni and extra cheese."},
            {"id": "pp3", "name": "Farmhouse", "price": 299, "veg": True, "emoji": "🥦", "desc": "Capsicum, onion, tomato, sweet corn, mushroom."},
            {"id": "pp4", "name": "Garlic Breadsticks", "price": 149, "veg": True, "emoji": "🥖", "desc": "Buttery, garlicky, baked fresh."},
            {"id": "pp5", "name": "Choco Lava Cake", "price": 129, "veg": True, "emoji": "🍫", "desc": "Warm molten chocolate center."},
        ],
    },
    {
        "id": "dragon-wok",
        "name": "Dragon Wok",
        "cuisine": "Chinese, Asian",
        "rating": 4.1,
        "time": "25-30 min",
        "cost": "₹300 for two",
        "emoji": "🥡",
        "color": "#d6336c",
        "image": "card-dragon-wok.jpg",
        "menu": [
            {"id": "dw1", "name": "Veg Hakka Noodles", "price": 180, "veg": True, "emoji": "🍜", "desc": "Wok-tossed noodles with crunchy vegetables."},
            {"id": "dw2", "name": "Chilli Chicken", "price": 260, "veg": False, "emoji": "🌶️", "desc": "Indo-Chinese favourite, sweet and spicy."},
            {"id": "dw3", "name": "Manchurian Balls", "price": 210, "veg": True, "emoji": "🥟", "desc": "Crisp veg balls tossed in tangy sauce."},
            {"id": "dw4", "name": "Spring Rolls", "price": 150, "veg": True, "emoji": "🫓", "desc": "Crispy rolls stuffed with veggies."},
        ],
    },
    {
        "id": "burger-barn",
        "name": "Burger Barn",
        "cuisine": "American, Fast Food",
        "rating": 4.3,
        "time": "15-20 min",
        "cost": "₹250 for two",
        "emoji": "🍔",
        "color": "#2b8a3e",
        "image": "card-burger-barn.jpg",
        "menu": [
            {"id": "bb1", "name": "Classic Cheese Burger", "price": 180, "veg": False, "emoji": "🍔", "desc": "Juicy patty, cheddar, house sauce."},
            {"id": "bb2", "name": "Crispy Veg Burger", "price": 150, "veg": True, "emoji": "🥬", "desc": "Crunchy veg patty with fresh lettuce."},
            {"id": "bb3", "name": "Loaded Fries", "price": 130, "veg": True, "emoji": "🍟", "desc": "Fries topped with cheese sauce and jalapenos."},
            {"id": "bb4", "name": "Chocolate Shake", "price": 140, "veg": True, "emoji": "🥤", "desc": "Thick and creamy chocolate shake."},
        ],
    },
    {
        "id": "sushi-stop",
        "name": "Sushi Stop",
        "cuisine": "Japanese, Sushi",
        "rating": 4.6,
        "time": "30-40 min",
        "cost": "₹600 for two",
        "emoji": "🍣",
        "color": "#1971c2",
        "image": "card-sushi-stop.jpg",
        "menu": [
            {"id": "ss1", "name": "California Roll", "price": 320, "veg": False, "emoji": "🍣", "desc": "Crab, avocado and cucumber."},
            {"id": "ss2", "name": "Veg Tempura Roll", "price": 280, "veg": True, "emoji": "🥑", "desc": "Crispy veg tempura wrapped in rice and nori."},
            {"id": "ss3", "name": "Miso Soup", "price": 120, "veg": True, "emoji": "🍲", "desc": "Light, savoury soybean broth."},
            {"id": "ss4", "name": "Chicken Teriyaki Bowl", "price": 350, "veg": False, "emoji": "🍱", "desc": "Grilled chicken glazed in teriyaki sauce over rice."},
        ],
    },
    {
        "id": "biryani-hub",
        "name": "Biryani Hub",
        "cuisine": "Biryani, Mughlai",
        "rating": 4.5,
        "time": "30-38 min",
        "cost": "₹320 for two",
        "emoji": "🍚",
        "color": "#e8590c",
        "image": "card-biryani-hub.jpg",
        "menu": [
            {"id": "bh1", "name": "Hyderabadi Chicken Biryani", "price": 280, "veg": False, "emoji": "🍗", "desc": "Slow-dum cooked basmati with tender chicken."},
            {"id": "bh2", "name": "Veg Dum Biryani", "price": 220, "veg": True, "emoji": "🥕", "desc": "Fragrant rice layered with mixed vegetables."},
            {"id": "bh3", "name": "Mutton Biryani", "price": 350, "veg": False, "emoji": "🍖", "desc": "Rich, slow-cooked mutton in aromatic basmati."},
            {"id": "bh4", "name": "Raita", "price": 40, "veg": True, "emoji": "🥣", "desc": "Cooling yogurt with cucumber and spices."},
        ],
    },
    {
        "id": "sweet-treats",
        "name": "Sweet Treats",
        "cuisine": "Desserts, Bakery",
        "rating": 4.7,
        "time": "20-28 min",
        "cost": "₹200 for two",
        "emoji": "🍰",
        "color": "#ae3ec9",
        "image": "card-sweet-treats.jpg",
        "menu": [
            {"id": "sw1", "name": "Gulab Jamun (2 pcs)", "price": 90, "veg": True, "emoji": "🍡", "desc": "Soft milk dumplings soaked in rose-cardamom syrup."},
            {"id": "sw2", "name": "Chocolate Brownie", "price": 120, "veg": True, "emoji": "🍫", "desc": "Fudgy brownie with a molten chocolate core."},
            {"id": "sw3", "name": "Rasmalai", "price": 110, "veg": True, "emoji": "🥛", "desc": "Soft paneer discs in sweet, saffron-kissed milk."},
            {"id": "sw4", "name": "Red Velvet Cupcake", "price": 100, "veg": True, "emoji": "🧁", "desc": "Moist red velvet topped with cream cheese frosting."},
        ],
    },
    {
        "id": "dosa-junction",
        "name": "Dosa Junction",
        "cuisine": "South Indian, Dosa",
        "rating": 4.3,
        "time": "22-28 min",
        "cost": "₹220 for two",
        "emoji": "🥞",
        "color": "#0ca678",
        "image": "card-dosa-junction.jpg",
        "menu": [
            {"id": "dj1", "name": "Masala Dosa", "price": 130, "veg": True, "emoji": "🥞", "desc": "Crisp rice crepe filled with spiced potato."},
            {"id": "dj2", "name": "Mysore Masala Dosa", "price": 150, "veg": True, "emoji": "🌶️", "desc": "Dosa spread with fiery red chutney and potato filling."},
            {"id": "dj3", "name": "Idli Sambar", "price": 90, "veg": True, "emoji": "🍚", "desc": "Steamed rice cakes with lentil sambar and chutney."},
            {"id": "dj4", "name": "Filter Coffee", "price": 50, "veg": True, "emoji": "☕", "desc": "Strong, frothy South Indian filter coffee."},
        ],
    },
    {
        "id": "roll-momo-corner",
        "name": "Roll & Momo Corner",
        "cuisine": "Rolls, Momos, Street Food",
        "rating": 4.2,
        "time": "18-24 min",
        "cost": "₹180 for two",
        "emoji": "🌯",
        "color": "#f59f00",
        "image": "card-roll-momo-corner.jpg",
        "menu": [
            {"id": "rm1", "name": "Chicken Kathi Roll", "price": 140, "veg": False, "emoji": "🌯", "desc": "Spiced chicken and onions rolled in a flaky paratha."},
            {"id": "rm2", "name": "Paneer Roll", "price": 120, "veg": True, "emoji": "🧀", "desc": "Grilled paneer and mint chutney in a soft roll."},
            {"id": "rm3", "name": "Steamed Veg Momos", "price": 110, "veg": True, "emoji": "🥟", "desc": "Delicate dumplings with a spicy chutney dip."},
            {"id": "rm4", "name": "Chilli Chicken Momos", "price": 150, "veg": False, "emoji": "🥟", "desc": "Pan-fried chicken momos tossed in chilli sauce."},
        ],
    },
    {
        "id": "juice-salad-bar",
        "name": "Juice & Salad Bar",
        "cuisine": "Beverages, Healthy Food",
        "rating": 4.4,
        "time": "15-20 min",
        "cost": "₹220 for two",
        "emoji": "🥤",
        "color": "#66a80f",
        "image": "card-juice-salad-bar.jpg",
        "menu": [
            {"id": "js1", "name": "Fresh Orange Juice", "price": 90, "veg": True, "emoji": "🍊", "desc": "Cold-pressed, no added sugar."},
            {"id": "js2", "name": "Watermelon Cooler", "price": 80, "veg": True, "emoji": "🍉", "desc": "Chilled watermelon juice with a hint of mint."},
            {"id": "js3", "name": "Greek Salad Bowl", "price": 180, "veg": True, "emoji": "🥗", "desc": "Crisp greens, feta, olives and a lemon vinaigrette."},
            {"id": "js4", "name": "Grilled Chicken Protein Bowl", "price": 220, "veg": False, "emoji": "🍗", "desc": "Grilled chicken, quinoa and roasted vegetables."},
        ],
    },
    {
        "id": "taco-fiesta",
        "name": "Taco Fiesta",
        "cuisine": "Mexican, Tex-Mex",
        "rating": 4.3,
        "time": "20-26 min",
        "cost": "₹300 for two",
        "emoji": "🌮",
        "color": "#d9480f",
        "image": "card-taco-fiesta.jpg",
        "menu": [
            {"id": "tf1", "name": "Loaded Beef Nachos", "price": 240, "veg": False, "emoji": "🧀", "desc": "Crisp nachos piled with beef, cheese and jalapenos."},
            {"id": "tf2", "name": "Chicken Tacos (3 pcs)", "price": 220, "veg": False, "emoji": "🌮", "desc": "Soft tortillas with spiced chicken and salsa."},
            {"id": "tf3", "name": "Veg Burrito Bowl", "price": 190, "veg": True, "emoji": "🌯", "desc": "Rice, beans, corn salsa and guacamole."},
            {"id": "tf4", "name": "Churros with Chocolate Dip", "price": 130, "veg": True, "emoji": "🍫", "desc": "Cinnamon-sugar churros with warm chocolate sauce."},
        ],
    },
    {
        "id": "grill-house",
        "name": "Grill House",
        "cuisine": "Continental, Steak",
        "rating": 4.6,
        "time": "32-40 min",
        "cost": "₹700 for two",
        "emoji": "🥩",
        "color": "#5f3dc4",
        "image": "card-grill-house.jpg",
        "menu": [
            {"id": "gh1", "name": "Grilled Beef Steak", "price": 650, "veg": False, "emoji": "🥩", "desc": "Char-grilled steak with herb butter and jus."},
            {"id": "gh2", "name": "Peri Peri Grilled Chicken", "price": 420, "veg": False, "emoji": "🍗", "desc": "Flame-grilled chicken basted in peri peri glaze."},
            {"id": "gh3", "name": "Grilled Veg Platter", "price": 350, "veg": True, "emoji": "🍆", "desc": "Charred seasonal vegetables with a herb drizzle."},
            {"id": "gh4", "name": "Mashed Potato", "price": 150, "veg": True, "emoji": "🥔", "desc": "Creamy, buttery mashed potato."},
        ],
    },
]

DELIVERY_FEE = 40
PLATFORM_FEE = 10
GST_RATE = 0.05


def all_items_by_id():
    lookup = {}
    for restaurant in RESTAURANTS:
        for item in restaurant["menu"]:
            lookup[item["id"]] = {**item, "restaurant_id": restaurant["id"], "restaurant_name": restaurant["name"]}
    return lookup


def get_restaurant(restaurant_id):
    for restaurant in RESTAURANTS:
        if restaurant["id"] == restaurant_id:
            return restaurant
    return None
