
import asyncio

from app.scraping.http_client import fetch_html
from app.scraping.html_parser import parse_products


async def main():

    url = "https://books.toscrape.com/"

    html = await fetch_html(url)

    products = parse_products(html)

    print("Total products extracted:", len(products))

    print("\nFirst 5 products:\n")

    for product in products[:5]:
        print(product)
        print("-" * 60)


if __name__ == "__main__":
    asyncio.run(main())
