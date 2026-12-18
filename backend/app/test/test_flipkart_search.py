
import asyncio

from app.scraping.http_client import fetch_html

SEARCH_URL = "https://www.flipkart.com/search?q=smartphone"


async def main():
    print("Fetching Flipkart search results...")

    try:
        html = await fetch_html(SEARCH_URL)

        print(f"\nHTML received: {len(html)} characters")
        print("\nFirst 1000 characters:\n")
        print(html[:1000])

        with open("flipkart_search.html", "w", encoding="utf-8") as file:
            file.write(html)

        print("\nHTML saved to flipkart_search.html")

    except Exception as error:
        print(f"\nRequest failed: {type(error).__name__}: {error}")


if __name__ == "__main__":
    asyncio.run(main())
