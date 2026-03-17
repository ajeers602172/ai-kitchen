"""
Validate that a product name refers to an edible food item.
Used by the admin product-creation endpoint.
"""

EDIBLE_CATEGORIES = {
    "vegetables", "grains", "meat", "dairy", "spices", "oils",
    "pulses", "fruits", "seafood", "snacks", "beverages",
    "bakery", "condiments", "nuts", "herbs", "eggs",
}

FOOD_KEYWORDS = {
    # vegetables
    "tomato","potato","onion","garlic","ginger","carrot","spinach","cabbage",
    "cauliflower","brinjal","eggplant","pumpkin","cucumber","radish","turnip",
    "corn","mushroom","zucchini","broccoli","asparagus","lettuce","kale","leek",
    "celery","artichoke","beetroot","okra","capsicum","pepper","pea","bean",
    # grains / flour
    "rice","wheat","flour","maida","semolina","oat","barley","millet","quinoa",
    "pasta","noodle","bread","roti","rye","buckwheat","besan","cornmeal","poha",
    # meat / poultry
    "chicken","mutton","beef","pork","lamb","turkey","duck","quail","venison",
    # seafood
    "fish","shrimp","prawn","crab","lobster","salmon","tuna","sardine","herring",
    "squid","octopus","anchovy","mackerel","tilapia","cod","hilsa","pomfret",
    # dairy / eggs
    "milk","butter","cheese","paneer","yogurt","curd","ghee","cream","whey",
    "egg","mozzarella","cheddar","ricotta","condensed",
    # pulses / legumes
    "dal","lentil","chana","rajma","moong","urad","masoor","chickpea","soybean",
    "tofu","edamame","kidney","black-eyed","split pea",
    # fruits
    "apple","banana","mango","grape","strawberry","blueberry","orange","lemon",
    "lime","pineapple","watermelon","papaya","guava","pomegranate","kiwi",
    "cherry","peach","plum","pear","fig","date","coconut","apricot",
    # spices / herbs
    "cumin","turmeric","chili","coriander","cardamom","clove","cinnamon",
    "bay","fenugreek","mustard","pepper","saffron","nutmeg","anise","oregano",
    "basil","thyme","rosemary","mint","parsley","dill","curry","masala",
    # oils / fats
    "oil","ghee","butter","lard","margarine","shortening","coconut oil",
    "olive","sunflower","groundnut","sesame","canola","palm",
    # nuts / seeds
    "almond","cashew","walnut","peanut","pistachio","pine nut","hazelnut",
    "flaxseed","chia","sesame","sunflower seed","pumpkin seed",
    # sweeteners
    "sugar","jaggery","honey","maple","molasses","stevia","palm sugar",
    # condiments / sauces
    "vinegar","soy sauce","ketchup","chutney","pickle","jam","marmalade",
    "mayonnaise","mustard sauce","tamarind","worcestershire",
    # beverages (food-grade)
    "tea","coffee","juice","milk","cocoa","lassi","buttermilk",
    # bakery / sweets
    "cake","biscuit","cookie","muffin","pastry","doughnut","brownie",
    "ladoo","barfi","halwa","kheer","payasam","gulab",
    # misc edible
    "salt","baking powder","baking soda","yeast","gelatin","agar","starch",
    "protein powder","nutrition","supplement","kombucha",
}

NON_FOOD_KEYWORDS = {
    "soap","shampoo","detergent","bleach","chemicals","petrol","diesel",
    "plastic","metal","wood","stone","glass","electronic","battery","cable",
    "medicine","tablet","pill","drug","alcohol","beer","wine","whiskey","vodka",
    "cigarette","tobacco","furniture","cloth","fabric","shoe","bag",
}


def is_edible_product(name: str, category: str) -> bool:
    name_lower = name.lower()
    cat_lower  = category.lower()

    # Reject non-food keywords
    for nf in NON_FOOD_KEYWORDS:
        if nf in name_lower:
            return False

    # Accept if category is a known food category
    if any(cat_lower == c for c in EDIBLE_CATEGORIES):
        return True

    # Accept if name contains a known food keyword
    for kw in FOOD_KEYWORDS:
        if kw in name_lower:
            return True

    return False
