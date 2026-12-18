
import re
from decimal import Decimal, InvalidOperation

from app.schema.product_listing import ProductListing


RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5
}


def normalize_json_ld(
    data: dict,
    platform: str,
    page_url: str | None = None
) -> ProductListing | None:

    product_type = data.get("@type")

    if isinstance(product_type, list):
        if "Product" not in product_type:
            return None
    elif product_type != "Product":
        return None

    offers = data.get("offers", {})

    if isinstance(offers, list):
        offers = offers[0] if offers else {}

    if not isinstance(offers, dict):
        return None

    raw_price = offers.get("price")
    currency = offers.get("priceCurrency")

    if currency != "INR" or raw_price is None:
        return None

    try:
        price = Decimal(str(raw_price))

        if not price.is_finite() or price <= 0:
            return None

    except (InvalidOperation, ValueError, TypeError):
        return None

    brand = data.get("brand")

    if isinstance(brand, dict):
        brand = brand.get("name")

    rating_data = data.get("aggregateRating", {})

    if not isinstance(rating_data, dict):
        rating_data = {}

    try:
        rating = (
            float(rating_data["ratingValue"])
            if rating_data.get("ratingValue") is not None
            else None
        )
    except (TypeError, ValueError):
        rating = None

    try:
        review_count = (
            int(rating_data["reviewCount"])
            if rating_data.get("reviewCount") is not None
            else None
        )
    except (TypeError, ValueError):
        review_count = None

    image = data.get("image")

    if isinstance(image, list):
        image = image[0] if image else None

    return ProductListing(
        platform=platform,
        title=data.get("name"),
        brand=brand,
        model=data.get("model"),
        description=data.get("description"),
        price=price,
        currency="INR",
        rating=rating,
        review_count=review_count,
        product_url=data.get("url") or page_url,
        image_url=image
    )


def normalize_html_product(
    data: dict,
    platform: str
) -> ProductListing | None:

    raw_price = data.get("price")

    if not raw_price:
        return None

    price_text = str(raw_price)

    if "₹" in price_text:
        currency = "INR"
    elif "£" in price_text:
        currency = "GBP"
    elif "$" in price_text:
        currency = "USD"
    else:
        return None

    if currency != "INR":
        return None

    numeric_price = re.sub(r"[^\d.]", "", price_text)

    try:
        price = Decimal(numeric_price)

        if not price.is_finite() or price <= 0:
            return None

    except (InvalidOperation, ValueError):
        return None

    rating = RATING_MAP.get(data.get("rating"))

    return ProductListing(
        platform=platform,
        title=data.get("title"),
        price=price,
        currency="INR",
        rating=rating,
        product_url=data.get("product_url"),
        image_url=data.get("image_url")
    )
