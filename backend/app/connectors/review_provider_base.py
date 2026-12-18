from abc import ABC, abstractmethod
from typing import Any

from app.schema.product_listing import ProductListing


class BaseReviewProvider(ABC):

    @abstractmethod
    async def fetch_reviews(
        self,
        product: ProductListing,
        max_reviews: int = 100
    ) -> list[dict[str, Any]]:
        """
        Retrieve publicly accessible customer reviews
        for a specific product from an authorized source.
        """
        pass