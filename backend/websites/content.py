from django.core.exceptions import ValidationError
from django.core.validators import URLValidator


def validate_cards(cards):
    if not isinstance(cards, list) or len(cards) > 100:
        raise ValidationError({"draft_cards": "Enter a list of at most 100 cards."})
    for card in cards:
        if not isinstance(card, dict) or set(card) - {"name", "detail", "image_url"}:
            raise ValidationError({"draft_cards": "Cards accept name, detail and image_url only."})
        if not isinstance(card.get("name"), str) or not card["name"].strip():
            raise ValidationError({"draft_cards": "Every card needs a name."})
        for key, limit in (("name", 150), ("detail", 500), ("image_url", 500)):
            value = card.get(key, "")
            if not isinstance(value, str) or len(value) > limit:
                raise ValidationError({"draft_cards": f"Invalid card {key}."})
        if card.get("image_url"):
            try:
                URLValidator(schemes=["https"])(card["image_url"])
            except ValidationError:
                raise ValidationError({"draft_cards": "Card images must use HTTPS URLs."})
