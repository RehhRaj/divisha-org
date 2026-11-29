from dataclasses import dataclass


@dataclass(frozen=True)
class Template:
    key: str
    label: str
    layout: str
    palette: str


TEMPLATES = {
    "restau": (
        Template("restaurant-classic", "Restaurant Classic", "classic", "terracotta"),
        Template("restaurant-dhaba", "Dhaba", "split", "saffron"),
        Template("restaurant-bistro", "Bistro", "editorial", "wine"),
        Template("restaurant-cafe", "Café", "card", "coffee"),
        Template("restaurant-night", "Night Dining", "banner", "midnight"),
    ),
    "edu": (
        Template("education-classic", "Education Classic", "classic", "forest"),
        Template("education-admissions", "Admissions", "split", "navy"),
        Template("education-campus", "Campus", "editorial", "plum"),
        Template("education-learning", "Learning Studio", "card", "teal"),
        Template("education-open-day", "Open Day", "banner", "blue"),
    ),
    "tour": (
        Template("tour-explorer", "Explorer", "classic", "forest"),
        Template("tour-adventure", "Adventure", "split", "rust"),
        Template("tour-heritage", "Heritage", "editorial", "sand"),
        Template("tour-escape", "Escape", "card", "ocean"),
        Template("tour-holidays", "Holidays", "banner", "violet"),
    ),
}


def template_choices(business_type):
    return tuple((item.key, item.label) for item in TEMPLATES.get(business_type, ()))


TEMPLATE_CHOICES = tuple(
    choice for business_type in TEMPLATES for choice in template_choices(business_type)
)


MENU_PRESETS = {
    "quick-order": ("Quick Order", ("home", "offerings", "contact"), True),
    "brand-store": ("Brand Store", ("home", "offerings", "about", "contact"), False),
    "school": ("School", ("home", "offerings", "about", "contact"), False),
    "tour": ("Tour", ("home", "offerings", "contact"), False),
}

BUSINESS_MENU_PRESETS = {
    "restau": ("quick-order", "brand-store"),
    "edu": ("school", "brand-store"),
    "tour": ("tour", "brand-store"),
}

TEMPLATE_MENU_DEFAULTS = {
    "restaurant-dhaba": "quick-order",
    "restaurant-bistro": "brand-store",
    "restaurant-cafe": "brand-store",
}

DEFAULT_MENU = "default"


def menu_choices(business_type):
    return (
        ("", "Existing header"),
        (DEFAULT_MENU, "Use website default"),
        *((key, MENU_PRESETS[key][0]) for key in BUSINESS_MENU_PRESETS.get(business_type, ())),
    )
