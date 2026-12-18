
from pathlib import Path
from bs4 import BeautifulSoup

html = Path("flipkart_debug.html").read_text(encoding="utf-8")

soup = BeautifulSoup(html, "html.parser")

cards = soup.select("div[data-id]")

print("Total cards:", len(cards))

for index, card in enumerate(cards[:2], start=1):

    print(f"\n{'=' * 60}")
    print(f"CARD {index}")
    print("=" * 60)

    print("Product ID:", card.get("data-id"))
    print("\nCard text:")
    print(card.get_text(" ", strip=True)[:1000])

    print("\nLinks:")

    for link in card.select("a[href]")[:5]:
        print({
            "href": link.get("href"),
            "class": link.get("class"),
            "text": link.get_text(" ", strip=True)[:150]
        })

    print("\nImages:")

    for img in card.select("img")[:3]:
        print({
            "src": img.get("src"),
            "data_src": img.get("data-src"),
            "alt": img.get("alt"),
            "class": img.get("class")
        })

    print("\nChild element classes:")

    for child in card.find_all(recursive=False)[:10]:
        print(child.name, child.get("class"))
