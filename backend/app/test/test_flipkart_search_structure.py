
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin

HTML_FILE = Path("flipkart_search.html")
BASE_URL = "https://www.flipkart.com"

html = HTML_FILE.read_text(encoding="utf-8")
soup = BeautifulSoup(html, "lxml")

# Find links that point to individual product pages.
product_links = soup.select('a[href*="/p/"]')

print(f"Total product links found: {len(product_links)}")

seen = set()
count = 0

for link in product_links:
    href = link.get("href", "")

    if not href or href in seen:
        continue

    seen.add(href)

    # Inspect nearby HTML to identify the product card.
    current = link
    card = link

    for _ in range(6):
        if current.parent is None:
            break

        current = current.parent
        card = current

        if current.get("data-id"):
            break

    title = link.get_text(" ", strip=True)
    card_text = card.get_text(" ", strip=True)

    print("\n" + "=" * 70)
    print("TITLE:", title[:200])
    print("URL:", urljoin(BASE_URL, href))
    print("CARD TAG:", card.name)
    print("CARD CLASSES:", card.get("class"))
    print("DATA ID:", card.get("data-id"))
    print("CARD TEXT:", card_text[:500])

    count += 1

    if count >= 10:
        break

print(f"\nInspected {count} product links.")
