
import asyncio

from app.connectors.meesho.meesho_provider import MeeshoSearchProvider


async def main():
    provider = MeeshoSearchProvider()

    queries = [
        "birthday gift",
        "vivo Y400 5G",
    ]

    for query in queries:
        print(f"\n========== {query} ==========")

        products = await provider.search_products(
            query=query,
            max_results=10,
        )

        for index, product in enumerate(products, start=1):
            print(f"\n{index}. {product['title']}")
            print("Price:", product["price"])
            print("Rating:", product["rating"])
            print("URL:", product["product_url"])


if __name__ == "__main__":
    asyncio.run(main())
