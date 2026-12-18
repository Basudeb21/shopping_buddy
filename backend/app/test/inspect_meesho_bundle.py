
import asyncio
import re
from urllib.parse import quote, urljoin

import httpx
from bs4 import BeautifulSoup

from app.scraping.http_client import DEFAULT_HEADERS


KEYWORDS = [
    "searchListing",
    "resetProductsRequest",
    "productRequestsComplete",
    "productsCount",
    "search_id",
    "search_session_id",
    "corrected_search_term",
    "catalogSearch",
    "catalogs",
    "graphql",
]


async def inspect():
    page_url = (
        "https://www.meesho.com/search?"
        f"q={quote('children birthday gift')}"
    )

    async with httpx.AsyncClient(
        headers=DEFAULT_HEADERS,
        timeout=30,
        follow_redirects=True,
    ) as client:

        response = await client.get(page_url)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        scripts = [
            urljoin(page_url, tag["src"])
            for tag in soup.find_all("script", src=True)
            if "_next/static/chunks/" in tag["src"]
        ]

        print("First-party JavaScript bundles:", len(scripts))

        semaphore = asyncio.Semaphore(6)

        async def fetch_script(url):
            async with semaphore:
                try:
                    result = await client.get(url)
                    result.raise_for_status()
                    return url, result.text
                except Exception as error:
                    print("Failed:", url, error)
                    return url, ""

        results = await asyncio.gather(
            *(fetch_script(url) for url in scripts)
        )

        for url, js in results:
            if not js:
                continue

            found = []

            for keyword in KEYWORDS:
                matches = list(re.finditer(
                    re.escape(keyword),
                    js,
                    re.IGNORECASE
                ))

                if matches:
                    found.append((keyword, matches))

            if not found:
                continue

            print("\n" + "=" * 75)
            print("BUNDLE:", url)
            print("SIZE:", len(js))

            for keyword, matches in found:
                print(f"\n--- {keyword}: {len(matches)} matches ---")

                for match in matches[:2]:
                    start = max(0, match.start() - 350)
                    end = min(len(js), match.end() + 650)

                    print(js[start:end])
                    print("-" * 35)


if __name__ == "__main__":
    asyncio.run(inspect())
