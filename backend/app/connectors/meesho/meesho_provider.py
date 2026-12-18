
import httpx

from app.connectors.provider_base import BaseProductDataProvider
from app.connectors.meesho.meesho_parser import extract_search_products
from app.scraping.http_client import DEFAULT_HEADERS


class MeeshoSearchProvider(BaseProductDataProvider):

    BASE_URL = "https://www.meesho.com"
    SEARCH_ENDPOINT = "/api/v1/products/search"

    async def search_products(
        self,
        query: str,
        max_results: int = 10
    ) -> list[dict]:

        search_url = f"{self.BASE_URL}/search"

        headers = {
            **DEFAULT_HEADERS,
            "Accept": "application/json, text/plain, */*",
            "Content-Type": "application/json",
            "MEESHO-ISO-COUNTRY-CODE": "IN",
            "Origin": self.BASE_URL,
        }

        payload = {
            "query": query,
            "type": "text_search",
            "page": 1,
            "offset": 0,
            "limit": 20,
            "sort_option": None,
            "selected_filters": [],
            "selectedFilterIds": [],
            "cursor": None,
            "isDevicePhone": False,
        }

        async with httpx.AsyncClient(
            headers=headers,
            timeout=30,
            follow_redirects=True,
        ) as client:

            # Establish a normal browsing session.
            page_response = await client.get(
                search_url,
                params={"q": query},
            )
            page_response.raise_for_status()

            # Fetch product search results.
            response = await client.post(
                f"{self.BASE_URL}{self.SEARCH_ENDPOINT}",
                json=payload,
            )
            response.raise_for_status()

            response_data = response.json()

        products = extract_search_products(
            response_data=response_data,
            max_results=max_results,
        )

        print(
            f"[MEESHO] Query: {query} | "
            f"Retrieved: {len(products)} products"
        )

        return products
