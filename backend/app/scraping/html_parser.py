
from urllib.parse import urljoin

from bs4 import BeautifulSoup


def parse_products(html: str, base_url: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    products = []

    product_cards = soup.select("article.product_pod")

    for card in product_cards:
        title_element = card.select_one("h3 a")
        price_element = card.select_one("p.price_color")
        rating_element = card.select_one("p.star-rating")
        image_element = card.select_one("div.image_container img")

        title = title_element.get("title") if title_element else None

        price = (
            price_element.get_text(strip=True)
            if price_element else None
        )

        rating = None
        if rating_element:
            classes = rating_element.get("class", [])
            rating = next(
                (value for value in classes if value != "star-rating"),
                None
            )

        product_url = None
        if title_element:
            product_url = urljoin(
                base_url,
                title_element.get("href", "")
            )

        image_url = None
        if image_element:
            image_url = urljoin(
                base_url,
                image_element.get("src", "")
            )

        products.append({
            "title": title,
            "price": price,
            "rating": rating,
            "product_url": product_url,
            "image_url": image_url
        })

    return products
