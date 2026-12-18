
from urllib.parse import urlencode

from app.connectors.provider_base import BaseProductDataProvider
from app.connectors.flipkart.flipkart_parser import extract_search_products
from app.scraping.http_client import fetch_html


class FlipkartSearchProvider(BaseProductDataProvider):

    BASE_URL = "https://www.flipkart.com"

    async def search_products(
        self,
        query: str,
        max_results: int = 10
    ) -> list[dict]:

        search_url = (
            f"{self.BASE_URL}/search?"
            f"{urlencode({'q': query})}"
        )

        html = await fetch_html(search_url)
        print(f"\n[DEBUG] URL: {search_url}")
        print(f"[DEBUG] HTML length: {len(html)}")

        from bs4 import BeautifulSoup

        soup = BeautifulSoup(html, "html.parser")

        print("[DEBUG] Product cards:", len(soup.select("div[data-id]")))
        print("[DEBUG] Page title:", soup.title.get_text(strip=True) if soup.title else "No title")

        with open("flipkart_debug.html", "w", encoding="utf-8") as file:
            file.write(html)

        products = extract_search_products(
            html=html,
            base_url=self.BASE_URL,
            max_results=max_results
        )

        return products
