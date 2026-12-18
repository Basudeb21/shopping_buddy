
from abc import ABC, abstractmethod

from app.schema.search_request import ProductSearchRequest
from app.schema.product_listing import ProductListing


class BaseStoreConnector(ABC):

    @abstractmethod
    async def search_products(
        self,
        request: ProductSearchRequest
    ) -> list[ProductListing]:
        """
        Search products from an authorized store data source.
        """
        pass
