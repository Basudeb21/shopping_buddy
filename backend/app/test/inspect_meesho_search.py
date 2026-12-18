
import asyncio
from urllib.parse import quote

from bs4 import BeautifulSoup
from app.scraping.http_client import fetch_html


async def inspect():
    query = "children birthday gift"
    url = f"https://www.meesho.com/search?q={quote(query)}"

    html = await fetch_html(url)
    soup = BeautifulSoup(html, "html.parser")

    container = soup.select_one(
        "div.ProductListingContent__ContainerStyled-sc-1nq4f9c-0"
    )

    if not container:
        print("Product listing container not found!")
        return

    print("Container found!")
    print("\nHTML:")
    print(container.prettify()[:15000])

    print("\n--- Direct children ---")

    for index, child in enumerate(container.find_all(recursive=False), 1):
        print(f"\nChild {index}")
        print("Tag:", child.name)
        print("Classes:", child.get("class"))
        print("Attributes:", child.attrs)
        print("Text:", child.get_text(" ", strip=True)[:300])


if __name__ == "__main__":
    asyncio.run(inspect())
