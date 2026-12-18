
import json
from pathlib import Path

from app.connectors.flipkart.flipkart_parser import extract_search_products


async def main():
    html = Path("flipkart_search.html").read_text(
        encoding="utf-8"
    )

    products = extract_search_products(
        html=html,
        max_results=10
    )

    print(f"\nProducts extracted: {len(products)}")

    for index, product in enumerate(products, start=1):
        print(f"\n{'=' * 60}")
        print(f"PRODUCT {index}")
        print(f"{'=' * 60}")

        print(json.dumps(
            product,
            indent=4,
            ensure_ascii=False
        ))

    Path("flipkart_products.json").write_text(
        json.dumps(products, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\nSaved to flipkart_products.json")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
