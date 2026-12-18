
import asyncio
from pathlib import Path
from urllib.parse import quote

from bs4 import BeautifulSoup
from app.scraping.http_client import fetch_html


async def test_meesho_page():

    query = "smartphone"
    url = f"https://www.meesho.com/search?q={quote(query)}"

    print(f"\nRequesting: {url}")

    try:
        html = await fetch_html(url)

        soup = BeautifulSoup(html, "html.parser")

        title = soup.title.get_text(strip=True) if soup.title else "No title"

        product_links = soup.select('a[href*="/p/"]')
        next_data = soup.find("script", id="__NEXT_DATA__")

        print("\n========== MEESHO PAGE DEBUG ==========")
        print(f"HTML length: {len(html)}")
        print(f"Page title: {title}")
        print(f"Product links: {len(product_links)}")
        print(f"Next.js data available: {next_data is not None}")

        if next_data:
            print(f"Next.js data length: {len(next_data.get_text())}")

        print("\nSample product links:")

        for link in product_links[:10]:
            print(
                link.get("href"),
                "|",
                link.get_text(" ", strip=True)[:100]
            )

        debug_file = Path("meesho_debug.html")
        debug_file.write_text(html, encoding="utf-8")

        print(f"\nHTML saved to: {debug_file.resolve()}")

    except Exception as error:
        print(f"\nMeesho request failed: {type(error).__name__}: {error}")


if __name__ == "__main__":
    asyncio.run(test_meesho_page())
