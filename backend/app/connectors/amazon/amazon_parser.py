
import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag


BASE_URL = "https://www.amazon.in"


def parse_price(value: str | None) -> float | None:
    if not value:
        return None

    match = re.search(r"[\d,]+(?:\.\d+)?", value)

    if not match:
        return None

    price = float(match.group().replace(",", ""))

    return price if price > 0 else None


def parse_rating(value: str | None) -> float | None:
    if not value:
        return None

    match = re.search(
        r"(\d+(?:\.\d+)?)\s+out of\s+5",
        value,
        re.IGNORECASE
    )

    if not match:
        return None

    rating = float(match.group(1))

    return rating if 0 <= rating <= 5 else None


def parse_review_count(value: str | None) -> int | None:
    if not value:
        return None

    match = re.search(r"[\d,]+", value)

    return int(match.group().replace(",", "")) if match else None


def get_text(card: Tag, selectors: list[str]) -> str | None:

    for selector in selectors:

        element = card.select_one(selector)

        if not element:
            continue

        value = (
            element.get("aria-label")
            or element.get_text(" ", strip=True)
        )

        if value:
            return value.strip()

    return None


def normalize_search_card(
    card: Tag,
    base_url: str = BASE_URL
) -> dict | None:

    asin = card.get("data-asin")

    # =========================================
    # PRODUCT TITLE
    # =========================================

    title = get_text(
        card,
        [
            "h2.a-size-medium.a-spacing-none span",
            "h2.a-size-medium span",
            "h2 span",
            "h2",
        ]
    )

    # =========================================
    # PRODUCT URL
    # =========================================

    link_element = card.select_one(
        "a.a-link-normal.s-link-style[href*='/dp/']"
    )

    if not link_element:
        link_element = card.select_one(
            "a[href*='/dp/']"
        )

    product_url = None

    if link_element:
        product_url = urljoin(
            base_url,
            link_element.get("href", "")
        )

    # =========================================
    # PRODUCT IMAGE
    # =========================================

    image_element = card.select_one(
        "img.s-image"
    )

    image_url = (
        image_element.get("src")
        or image_element.get("data-src")
        if image_element else None
    )

    # =========================================
    # CURRENT PRICE
    # =========================================

    current_price_element = card.select_one(
        ".a-price:not(.a-text-price) .a-offscreen"
    )

    current_price = parse_price(
        current_price_element.get_text(strip=True)
        if current_price_element else None
    )

    # =========================================
    # ORIGINAL PRICE
    # =========================================

    original_price_element = card.select_one(
        ".a-text-price .a-offscreen"
    )

    original_price = parse_price(
        original_price_element.get_text(strip=True)
        if original_price_element else None
    )

    # =========================================
    # RATING
    # =========================================

    rating = parse_rating(
        get_text(
            card,
            [
                "a.mvt-review-star-mini-popover",
                "span.a-icon-alt",
                "[aria-label*='out of 5']"
            ]
        )
    )

    # =========================================
    # REVIEW COUNT
    # =========================================

    review_count = parse_review_count(
        get_text(
            card,
            [
                "a[href*='customerReviews'].s-underline-text",
                "a[href*='customerReviews']",
                "span.a-size-base.s-underline-text"
            ]
        )
    )

    # =========================================
    # BRAND
    # =========================================

    brand = get_text(
        card,
        [
            "h2.a-size-mini span",
            ".a-row.a-size-base.a-color-secondary span"
        ]
    )

    # =========================================
    # SPONSORED LISTING
    # =========================================

    sponsored = (
        "AdHolder" in card.get("class", [])
        or card.select_one(
            ".puis-sponsored-label-text"
        ) is not None
    )

    # =========================================
    # VALIDATION
    # =========================================

    if not title or not product_url or current_price is None:
        return None

    return {
        "product_id": asin,
        "title": title,
        "brand": brand,
        "model": None,
        "description": None,
        "price": current_price,
        "original_price": original_price,
        "rating": rating,
        "review_count": review_count,
        "seller": None,
        "availability": None,
        "delivery_charge": None,
        "product_url": product_url,
        "image_url": image_url,
        "attributes": {
            "sponsored": sponsored
        }
    }


def extract_search_products(
    html: str,
    base_url: str = BASE_URL,
    max_results: int = 10
) -> list[dict]:

    soup = BeautifulSoup(html, "html.parser")

    cards = soup.select(
        "div[data-component-type='s-search-result'][data-asin]"
    )

    products = []
    seen_asins = set()

    for card in cards:

        product = normalize_search_card(
            card,
            base_url
        )

        if not product:
            continue

        asin = product.get("product_id")

        if asin and asin in seen_asins:
            continue

        if asin:
            seen_asins.add(asin)

        products.append(product)

        if len(products) >= max_results:
            break

    return products
