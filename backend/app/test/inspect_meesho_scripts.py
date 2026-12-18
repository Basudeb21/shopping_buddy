
import asyncio
from urllib.parse import quote
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from app.scraping.http_client import fetch_html


async def inspect():
    query = "children birthday gift"
    url = f"https://www.meesho.com/search?q={quote(query)}"

    html = await fetch_html(url)
    soup = BeautifulSoup(html, "html.parser")

    print("JavaScript files found:\n")

    scripts = soup.find_all("script", src=True)

    for index, script in enumerate(scripts, start=1):
        script_url = urljoin(url, script["src"])

        print(f"{index}. {script_url}")


if __name__ == "__main__":
    asyncio.run(inspect())
