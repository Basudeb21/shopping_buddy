
import asyncio

from app.scraping.http_client import fetch_html


async def main():

    url = "https://books.toscrape.com/"

    html = await fetch_html(url)

    print("HTML fetched successfully!")
    print("HTML length:", len(html))
    print("\nFirst 500 characters:\n")
    print(html[:500])


if __name__ == "__main__":
    asyncio.run(main())
