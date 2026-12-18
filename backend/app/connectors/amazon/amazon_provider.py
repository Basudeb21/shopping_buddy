
from urllib.parse import urlencode
from pathlib import Path

from bs4 import BeautifulSoup

from app.connectors.provider_base import BaseProductDataProvider
from app.connectors.amazon.amazon_parser import extract_search_products
from app.scraping.http_client import fetch_html


class AmazonSearchProvider(BaseProductDataProvider):

    BASE_URL = "https://www.amazon.in"

    async def search_products(
        self,
        query: str,
        max_results: int = 10
    ) -> list[dict]:

        search_url = (
            f"{self.BASE_URL}/s?"
            f"{urlencode({'k': query})}"
        )

        html = await fetch_html(search_url)

        # Temporary debugging
        soup = BeautifulSoup(html, "html.parser")

        print(f"\n[DEBUG] URL: {search_url}")
        print(f"[DEBUG] HTML length: {len(html)}")

        print(
            "[DEBUG] Page title:",
            soup.title.get_text(strip=True) if soup.title else "No title"
        )

        print(
            "[DEBUG] Product cards:",
            len(soup.select(
                "div[data-component-type='s-search-result'][data-asin]"
            ))
        )

        print(
            "[DEBUG] ASIN elements:",
            len(soup.select("[data-asin]"))
        )

        page_text = soup.get_text(" ", strip=True).lower()

        for indicator in [
            "robot check",
            "captcha",
            "enter the characters",
            "sorry, we just need to make sure",
            "access denied"
        ]:
            if indicator in page_text:
                print(f"[DEBUG] Possible access restriction: {indicator}")

        Path("amazon_debug.html").write_text(
            html,
            encoding="utf-8"
        )

        print("[DEBUG] HTML saved to amazon_debug.html")

        products = extract_search_products(
            html=html,
            base_url=self.BASE_URL,
            max_results=max_results
        )

        print("[DEBUG] Extracted products:", len(products))

        return products
