
import asyncio
import httpx
import re

from app.scraping.http_client import DEFAULT_HEADERS

APP_BUNDLE = (
    "https://www.meesho.com/_next/static/chunks/"
    "pages/_app-b85879a924ebef53.js"
)

MODULE_IDS = ["1693", "48061", "2190", "49054", "38557"]

async def inspect():
    async with httpx.AsyncClient(
        headers=DEFAULT_HEADERS,
        timeout=30,
        follow_redirects=True,
    ) as client:
        response = await client.get(APP_BUNDLE)
        response.raise_for_status()
        js = response.text

    for module_id in MODULE_IDS:
        print("\n" + "=" * 70)
        print(f"MODULE: {module_id}")

        pattern = rf"(?:^|[{{,]){module_id}:"
        matches = list(re.finditer(pattern, js))

        if not matches:
            print("Module not found")
            continue

        for match in matches[:2]:
            start = match.start()
            end = min(len(js), start + 5000)
            print(js[start:end])
            print("\n" + "-" * 50)

if __name__ == "__main__":
    asyncio.run(inspect())
