
import asyncio

from app.connectors.amazon.amazon_review_provider import (
    AmazonReviewProvider
)
from app.schema.product_listing import ProductListing


async def main():

    product = ProductListing(
        platform="Amazon",
        product_id="B0CFW21MG7",
        title="Test Product",
        price=1000,
        product_url="https://www.amazon.in/",
        currency="INR"
    )

    provider = AmazonReviewProvider()

    try:
        reviews = await provider.fetch_reviews(
            product=product,
            max_reviews=10
        )

        print(f"\nTotal reviews collected: {len(reviews)}")

        for index, review in enumerate(reviews, start=1):

            print(f"\nReview {index}")
            print("Title:", review["review_title"])
            print("Rating:", review["rating"])
            print("Text:", review["review_text"][:200])
            print("Verified:", review["verified_purchase"])

    except Exception as error:
        print(f"\nReview collection failed: {error}")


if __name__ == "__main__":
    asyncio.run(main())
