
import asyncio

from app.scraping.http_client import fetch_html
from app.scraping.structured_data import extract_json_ld
from app.scraping.normalizer import normalize_json_ld


PRODUCT_URL = (
    "https://www.flipkart.com/"
    "samsung-galaxy-s25-5g-snapdragon-silver-shadow-128-gb/"
    "p/itm957543a944c80"
)


async def main():
    print("Fetching actual product page...")

    try:
        html = await fetch_html(PRODUCT_URL)

        print(f"HTML received: {len(html)} characters")

        structured_data = extract_json_ld(html)

        print(f"JSON-LD blocks found: {len(structured_data)}")

        products = []

        for item in structured_data:
            product = normalize_json_ld(
                item,
                platform="Flipkart",
                page_url=PRODUCT_URL
            )

            if product:
                products.append(product)

        if not products:
            print("No usable Product JSON-LD found.")
            print("We will need to inspect the returned HTML.")
            return

        for index, product in enumerate(products, start=1):
            print(f"\nProduct {index}")
            print(product.model_dump_json(indent=2))

    except Exception as error:
        print(f"Request failed: {type(error).__name__}: {error}")


if __name__ == "__main__":
    asyncio.run(main())
