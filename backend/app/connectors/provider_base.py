
from abc import ABC, abstractmethod
from typing import Any


class BaseProductDataProvider(ABC):

    @abstractmethod
    async def search_products(
        self,
        query: str,
        max_results: int = 10
    ) -> list[dict[str, Any]]:
        """
        Retrieve product records from an authorized data source.
        """
        pass
