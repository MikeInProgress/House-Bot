CATEGORY_MAPPING = {
    14: ("apartment", "sale"),
    15: ("apartment", "rent"),
    16: ("apartment", "exchange"),

    18: ("house", "sale"),
    20: ("house", "rent"),
    22: ("house", "exchange"),

    24: ("plot", "sale"),
    25: ("plot", "rent"),
    1311: ("plot", "exchange"),
}


PROPERTY_TYPE_MAPPING = {
    "apartment": "apartment",
    "house": "house",
    "offices": "commercial",
    "plot" : "plot",
}


TRANSACTION_MAPPING = {
    "sale": "sale",
    "rent": "rent",
}


ROOMS_MAPPING = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
}


BOOLEAN_MAPPING = {
    "yes": True,
    "no": False,
    "tak": True,
    "nie": False,
}