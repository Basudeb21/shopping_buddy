
import asyncio

from app.connectors.amazon import (
    AmazonConnector,
    AmazonSearchProvider
)
from app.schema.search_request import ProductSearchRequest


async def main():

    provider = AmazonSearchProvider()
    connector = AmazonConnector(provider)

    request = ProductSearchRequest(
        query="vivo Y400 5G",
        platforms=["amazon"],
        max_results_per_platform=10
    )

    print("\nSearching Amazon India...")

    products = await connector.search_products(request)

    print("\n========== AMAZON RESULTS ==========")
    print("Products retrieved:", len(products))

    for index, product in enumerate(products, start=1):

        print(f"\n{index}. {product.title}")
        print("ASIN:", product.product_id)
        print("Price:", product.price)
        print("Original price:", product.original_price)
        print("Rating:", product.rating)
        print("Reviews:", product.review_count)
        print("URL:", product.product_url)


if __name__ == "__main__":
    asyncio.run(main())
