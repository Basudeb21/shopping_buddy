
from app.schema.search_request import ProductSearchRequest
from app.connectors.base import BaseStoreConnector


class WebScrapingAgent:

    def __init__(
        self,
        connectors: dict[str, BaseStoreConnector]
    ):
        self.connectors = connectors

    async def search(
        self,
        request: ProductSearchRequest
    ):
        results = {}

        for platform in request.platforms:

            connector = self.connectors.get(platform)

            if connector is None:
                results[platform] = {
                    "status": "not_configured",
                    "products": []
                }
                continue

            try:
                products = await connector.search_products(
                    request
                )

                results[platform] = {
                    "status": "success",
                    "products": products
                }

            except Exception as error:
                results[platform] = {
                    "status": "failed",
                    "error": str(error),
                    "products": []
                }

        return results
