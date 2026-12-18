
import asyncio

from app.agents.web_scraping_agent import WebScrapingAgent
from app.agents.product_matching_agent import ProductMatchingAgent
from app.connectors.flipkart.flipkart import FlipkartConnector
from app.connectors.flipkart.flipkart_provider import FlipkartSearchProvider
from app.schema.search_request import ProductSearchRequest
from app.schema.product import ProductMetaData


async def main():

    # Retrieve actual Flipkart products
    provider = FlipkartSearchProvider()

    connector = FlipkartConnector(provider=provider)

    agent = WebScrapingAgent(
        connectors={"flipkart": connector}
    )

    request = ProductSearchRequest(
        query="smartphone",
        platforms=["flipkart"],
        max_results_per_platform=10
    )

    results = await agent.search(request)

    products = results["flipkart"]["products"]

    # User requirements
    requirements = ProductMetaData(
        name="smartphone",
        category="smartphone",
        min_price=10000,
        max_price=20000,
        preferred_brands=["Samsung", "LAVA"],
        color=[]
    )

    # Match products
    matcher = ProductMatchingAgent()

    matches = matcher.match_products(
        requirements,
        products
    )

    for match in matches:
        print("\n", "=" * 50)
        print("Product:", match["title"])
        print("Status:", match["status"])
        print("Checks:", match["checks"])


if __name__ == "__main__":
    asyncio.run(main())
