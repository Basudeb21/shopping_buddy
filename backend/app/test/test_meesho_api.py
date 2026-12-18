
import asyncio
import json
from pathlib import Path

import httpx

from app.scraping.http_client import DEFAULT_HEADERS


API_URL = "https://www.meesho.com/api/v1/products/search"

QUERIES = [
    "birthday gift",
    "vivo Y400 5G",
]


async def search_meesho(client, query):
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

    response = await client.get(
        "https://www.meesho.com/search",
        params={"q": query},
    )
    response.raise_for_status()

    response = await client.post(API_URL, json=payload)
    response.raise_for_status()

    return response.json()


def display_results(query, data):
    catalogs = data.get("catalogs", [])

    print("\n" + "=" * 75)
    print(f"SEARCH QUERY: {query}")
    print("=" * 75)

    print("Total results:", len(catalogs))
    print("API count:", data.get("count"))

    for index, item in enumerate(catalogs[:10], start=1):
        reviews = item.get("catalog_reviews_summary") or {}

        print(f"\n{index}. {item.get('hero_product_name') or item.get('name')}")
        print("   Price:", item.get("min_product_price"))
        print("   Rating:", reviews.get("average_rating"))
        print("   Rating count:", reviews.get("rating_count"))
        print("   Product ID:", item.get("product_id"))
        print("   URL:", f"https://www.meesho.com/s/p/{item.get('product_id')}")
        print("   Image:", item.get("image"))


async def main():
    headers = {
        **DEFAULT_HEADERS,
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json",
        "MEESHO-ISO-COUNTRY-CODE": "IN",
        "Origin": "https://www.meesho.com",
    }

    output = {}

    async with httpx.AsyncClient(
        headers=headers,
        timeout=30,
        follow_redirects=True,
    ) as client:

        for query in QUERIES:
            print(f"\nSearching Meesho: {query}")

            try:
                data = await search_meesho(client, query)
                output[query] = data
                display_results(query, data)

            except httpx.HTTPStatusError as error:
                print("HTTP error:", error.response.status_code)
                print(error.response.text[:1000])

            except Exception as error:
                print("Error:", error)

    Path("meesho_two_scenario_results.json").write_text(
        json.dumps(output, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("\nSaved: meesho_two_scenario_results.json")


if __name__ == "__main__":
    asyncio.run(main())
