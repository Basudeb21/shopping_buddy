
import asyncio

from app.agents.web_scraping_agent import WebScrapingAgent
from app.connectors.flipkart.flipkart import FlipkartConnector
from app.connectors.flipkart.flipkart_provider import FlipkartSearchProvider
from app.schema.search_request import ProductSearchRequest


async def main():

    provider = FlipkartSearchProvider()

    connector = FlipkartConnector(
        provider=provider
    )

    agent = WebScrapingAgent(
        connectors={
            "flipkart": connector
        }
    )

    request = ProductSearchRequest(
        query="smartphone",
        platforms=["flipkart"],
        max_results_per_platform=10
    )

    results = await agent.search(request)

    flipkart_results = results["flipkart"]

    print("\nStatus:", flipkart_results["status"])

    products = flipkart_results["products"]

    print("Products retrieved:", len(products))

    for index, product in enumerate(products, start=1):

        print(f"\n{'=' * 50}")
        print(f"PRODUCT {index}")
        print(f"{'=' * 50}")

        print("Title:", product.title)
        print("Price:", product.price)
        print("Original Price:", product.original_price)
        print("Rating:", product.rating)
        print("Reviews:", product.review_count)
        print("Product ID:", product.product_id)
        print("URL:", product.product_url)
        print("Specifications:", product.attributes)


if __name__ == "__main__":
    asyncio.run(main())
