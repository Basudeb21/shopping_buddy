
import json
import re
from typing import Any
from urllib.parse import urljoin

from bs4 import BeautifulSoup


# =========================================================
# FLIPKART SEARCH RESULTS PARSER
# =========================================================

def extract_search_products(
    html: str,
    base_url: str = "https://www.flipkart.com",
    max_results: int = 10
) -> list[dict[str, Any]]:
    """
    Extract multiple product listings from Flipkart search HTML.

    Returns normalized dictionaries compatible with
    the FlipkartConnector provider interface.
    """

    soup = BeautifulSoup(html, "lxml")

    product_cards = soup.select("div[data-id]")

    products = []
    seen_ids = set()

    for card in product_cards:

        product_id = card.get("data-id")

        if not product_id or product_id in seen_ids:
            continue

        product = normalize_search_card(card, base_url)

        if not product:
            continue

        product["product_id"] = product_id

        products.append(product)
        seen_ids.add(product_id)

        if len(products) >= max_results:
            break

    return products



def normalize_search_card(card, base_url="https://www.flipkart.com"):

    from urllib.parse import urljoin
    import re

    product_id = card.get("data-id")

    # Find product title.
    title_element = (
        card.select_one(".RG5Slk")
        or card.select_one(".pIpigb")
    )

    title = None

    if title_element:
        title = title_element.get_text(" ", strip=True)

    # Find product URL.
    link = card.select_one('a[href*="/p/"]')

    product_url = None

    if link:
        product_url = urljoin(base_url, link.get("href"))

    # Find product image.
    image_element = card.select_one("img.UCc1lI")

    image_url = None

    if image_element:
        image_url = image_element.get("src")

    # Find price elements.
    current_price_element = (
        card.select_one(".hZ3P6w")
        or card.select_one(".fb4uj3")
    )

    original_price_element = (
        card.select_one(".kRYCnD")
    )

    current_price = None
    original_price = None

    if current_price_element:

        price_text = current_price_element.get_text(
            " ", strip=True
        )

        prices = re.findall(
            r"₹\s*([\d,]+(?:\.\d+)?)",
            price_text
        )

        if prices:
            current_price = float(prices[0].replace(",", ""))

        if len(prices) > 1:
            original_price = float(prices[1].replace(",", ""))

    if original_price_element:

        original_text = original_price_element.get_text(
            " ", strip=True
        )

        prices = re.findall(
            r"[\d,]+(?:\.\d+)?",
            original_text
        )

        if prices:
            original_price = float(prices[0].replace(",", ""))

    if not title or not current_price or not product_url:
        return None

    return {
        "product_id": product_id,
        "title": title,
        "price": current_price,
        "original_price": original_price,
        "product_url": product_url,
        "image_url": image_url,
        "rating": None,
        "review_count": None,
        "brand": None,
        "model": None,
        "description": None,
        "seller": None,
        "availability": None,
        "delivery_charge": None,
        "attributes": {}
    }



def parse_price(value: str) -> float | None:
    """Convert Flipkart price text into a numeric value."""

    if not value:
        return None

    cleaned = re.sub(r"[^\d.]", "", value)

    if not cleaned:
        return None

    try:
        return float(cleaned)
    except ValueError:
        return None


# =========================================================
# EXISTING JSON-LD PRODUCT EXTRACTOR
# =========================================================

def extract_product_data(html: str) -> dict[str, Any] | None:
    """
    Extract one product from HTML structured data.
    Preserved for individual product pages.
    """

    soup = BeautifulSoup(html, "lxml")

    scripts = soup.select(
        'script[type="application/ld+json"]'
    )

    for script in scripts:
        raw_data = script.string or script.get_text(strip=True)

        if not raw_data:
            continue

        try:
            data = json.loads(raw_data)
        except json.JSONDecodeError:
            continue

        products = find_product_objects(data)

        for product in products:
            normalized = normalize_product(product)

            if normalized:
                return normalized

    return None


def find_product_objects(data: Any) -> list[dict]:
    """Find Product objects inside JSON-LD structures."""

    if isinstance(data, list):
        results = []

        for item in data:
            results.extend(find_product_objects(item))

        return results

    if not isinstance(data, dict):
        return []

    results = []

    product_type = data.get("@type")

    if product_type == "Product":
        results.append(data)

    elif isinstance(product_type, list) and "Product" in product_type:
        results.append(data)

    if isinstance(data.get("@graph"), list):
        results.extend(find_product_objects(data["@graph"]))

    return results


def normalize_product(data: dict) -> dict | None:
    """Convert JSON-LD Product data into provider format."""

    offers = data.get("offers", {})

    if isinstance(offers, list):
        offers = offers[0] if offers else {}

    if not isinstance(offers, dict):
        offers = {}

    brand = data.get("brand")

    if isinstance(brand, dict):
        brand = brand.get("name")

    price = offers.get("price")

    if price is None:
        return None

    return {
        "title": data.get("name"),
        "brand": brand,
        "model": data.get("model"),
        "description": data.get("description"),
        "price": price,
        "original_price": None,
        "rating": (
            data.get("aggregateRating", {}).get("ratingValue")
            if isinstance(data.get("aggregateRating"), dict)
            else None
        ),
        "review_count": (
            data.get("aggregateRating", {}).get("reviewCount")
            if isinstance(data.get("aggregateRating"), dict)
            else None
        ),
        "product_url": data.get("url"),
        "image_url": data.get("image"),
        "seller": None,
        "availability": offers.get("availability"),
        "delivery_charge": None,
        "attributes": {}
    }
