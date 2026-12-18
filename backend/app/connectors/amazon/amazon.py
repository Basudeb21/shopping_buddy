
from app.connectors.base import BaseStoreConnector
from app.connectors.provider_base import BaseProductDataProvider
from app.schema.search_request import ProductSearchRequest
from app.schema.product_listing import ProductListing


class AmazonConnector(BaseStoreConnector):

    def __init__(self, provider: BaseProductDataProvider):
        self.provider = provider

    async def search_products(
        self,
        request: ProductSearchRequest
    ) -> list[ProductListing]:

        raw_products = await self.provider.search_products(
            query=request.query,
            max_results=request.max_results_per_platform
        )

        products = []

        for item in raw_products:

            try:
                product = ProductListing(
                    platform="Amazon",
                    product_id=item.get("product_id"),
                    title=item["title"],
                    brand=item.get("brand"),
                    model=item.get("model"),
                    description=item.get("description"),
                    price=item["price"],
                    original_price=item.get("original_price"),
                    currency="INR",
                    rating=item.get("rating"),
                    review_count=item.get("review_count"),
                    seller=item.get("seller"),
                    availability=item.get("availability"),
                    delivery_charge=item.get("delivery_charge"),
                    product_url=item["product_url"],
                    image_url=item.get("image_url"),
                    attributes=item.get("attributes", {})
                )

                products.append(product)

            except (ValueError, TypeError, KeyError) as error:
                print(f"Invalid Amazon product skipped: {error}")

        return products
