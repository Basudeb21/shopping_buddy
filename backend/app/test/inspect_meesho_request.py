
import asyncio
import re
import httpx

from app.scraping.http_client import DEFAULT_HEADERS

BASE = "https://www.meesho.com/_next/static/chunks/"

BUNDLES = [
    "8725-30be16f2a3c05e2d.js",
    "pages/_app-b85879a924ebef53.js",
]

MODULES = ["95284", "31302", "48061"]


def extract_module(js, module_id):
    match = re.search(rf"(?:^|[,{{]){module_id}:", js)

    if not match:
        return None

    start = match.start()
    next_module = re.search(r",\d+:", js[match.end():])

    if next_module:
        end = match.end() + next_module.start()
    else:
        end = min(len(js), start + 15000)

    return js[start:end]


async def inspect():
    async with httpx.AsyncClient(
        headers=DEFAULT_HEADERS,
        timeout=30,
        follow_redirects=True,
    ) as client:

        for bundle in BUNDLES:
            url = BASE + bundle
            response = await client.get(url)
            response.raise_for_status()

            js = response.text

            print("\n" + "=" * 80)
            print("BUNDLE:", bundle)

            for module_id in MODULES:
                module = extract_module(js, module_id)

                if module:
                    print(f"\n--- MODULE {module_id} ---")
                    print(module[:12000])


if __name__ == "__main__":
    asyncio.run(inspect())
