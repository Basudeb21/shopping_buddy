
import asyncio

from app.connectors.meesho import MeeshoSearchProvider


async def test_meesho_search():
    provider = MeeshoSearchProvider()

    query = "children birthday gift"

    print(f"\nSearching Meesho for: {query}")
    print("=" * 60)

    try:
        products = await provider.search_products(
            query=query,
            max_results=10
        )

        print(f"\nProducts retrieved: {len(products)}")

        for index, product in enumerate(products, start=1):
            print(f"\n--- Product {index} ---")
            for key, value in product.items():
                print(f"{key}: {value}")

    except Exception as error:
        print(f"\nSearch failed: {type(error).__name__}: {error}")


if __name__ == "__main__":
    asyncio.run(test_meesho_search())
