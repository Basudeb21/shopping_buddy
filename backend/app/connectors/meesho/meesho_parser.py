
from typing import Any
from decimal import Decimal, InvalidOperation


def parse_price(value: Any) -> Decimal | None:
    if value is None:
        return None

    try:
        price = Decimal(str(value).replace(",", "").strip())
        return price if price > 0 else None
    except (InvalidOperation, ValueError):
        return None


def parse_rating(value: Any) -> float | None:
    if value is None:
        return None

    try:
        rating = float(value)
        return rating if 0 <= rating <= 5 else None
    except (TypeError, ValueError):
        return None


def parse_review_count(value: Any) -> int | None:
    if value is None:
        return None

    try:
        return max(0, int(value))
    except (TypeError, ValueError):
        return None


def extract_search_products(
    response_data: dict[str, Any],
    max_results: int = 10,
) -> list[dict[str, Any]]:

    catalogs = response_data.get("catalogs", [])

    if not isinstance(catalogs, list):
        return []

    products = []

    for item in catalogs:
        if not isinstance(item, dict):
            continue

        title = (
            item.get("hero_product_name")
            or item.get("name")
        )

        price = parse_price(
            item.get("min_product_price")
            or item.get("min_catalog_price")
        )

        product_id = item.get("product_id")
        slug = item.get("slug")

        if not title or price is None or not product_id:
            continue

        reviews = item.get("catalog_reviews_summary") or {}
        shipping = item.get("shipping") or {}

        product_url = (
            f"https://www.meesho.com/s/p/{product_id}"
        )

        products.append({
            "platform": "meesho",
            "product_id": str(product_id),
            "title": title,
            "brand": None,
            "model": None,
            "description": item.get("full_details"),
            "price": price,
            "original_price": None,
            "currency": "INR",
            "rating": parse_rating(
                reviews.get("average_rating")
            ),
            "review_count": parse_review_count(
                reviews.get("rating_count")
            ),
            "seller": None,
            "availability": (
                "available" if item.get("valid") else "unknown"
            ),
            "delivery_charge": parse_price(
                shipping.get("charges")
            ),
            "product_url": product_url,
            "image_url": (
                item.get("image")
                or next(iter(item.get("images") or []), None)
            ),
            "attributes": {
                "catalog_id": item.get("catalogId") or item.get("id"),
                "category": item.get("sub_sub_category_name"),
                "slug": slug,
                "shipping": shipping,
                "catalog_price": item.get("min_catalog_price"),
                "product_attributes": item.get("product_attributes", []),
            },
        })

        if len(products) >= max_results:
            break

    return products
