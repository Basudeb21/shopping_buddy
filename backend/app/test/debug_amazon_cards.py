
from pathlib import Path
from bs4 import BeautifulSoup

html = Path("amazon_debug.html").read_text(encoding="utf-8")
soup = BeautifulSoup(html, "html.parser")

cards = soup.select(
    "div[data-component-type='s-search-result'][data-asin]"
)

print("Total cards:", len(cards))

for index, card in enumerate(cards[:3], start=1):

    print(f"\n{'=' * 60}")
    print(f"CARD {index}")
    print("=" * 60)

    print("ASIN:", card.get("data-asin"))

    print("\nCard text:")
    print(card.get_text(" ", strip=True)[:1000])

    print("\nHeadings:")

    for heading in card.select("h2")[:3]:
        print({
            "text": heading.get_text(" ", strip=True),
            "html": str(heading)[:500]
        })

    print("\nLinks:")

    for link in card.select("a[href]")[:5]:
        print({
            "href": link.get("href"),
            "class": link.get("class"),
            "text": link.get_text(" ", strip=True)[:150]
        })

    print("\nPrices:")

    for price in card.select(".a-price")[:5]:
        print({
            "class": price.get("class"),
            "text": price.get_text(" ", strip=True),
            "offscreen": [
                x.get_text(strip=True)
                for x in price.select(".a-offscreen")
            ]
        })

    print("\nImages:")

    for img in card.select("img")[:3]:
        print({
            "src": img.get("src"),
            "alt": img.get("alt"),
            "class": img.get("class")
        })
