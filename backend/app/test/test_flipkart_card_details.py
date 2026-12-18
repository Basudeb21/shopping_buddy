
from pathlib import Path
from bs4 import BeautifulSoup

html = Path("flipkart_search.html").read_text(encoding="utf-8")
soup = BeautifulSoup(html, "lxml")

cards = soup.select("div[data-id]")

print("Product cards found:", len(cards))

if not cards:
    print("No product cards found.")
    raise SystemExit

card = cards[0]

print("\nPRODUCT CARD:", card.get("data-id"))
print("=" * 70)

for element in card.find_all(True):
    classes = element.get("class", [])
    text = element.get_text(" ", strip=True)

    # Print useful elements only.
    if (
        element.name == "img"
        or classes
        or "₹" in text
    ):
        print({
            "tag": element.name,
            "class": classes,
            "text": text[:150],
            "src": element.get("src"),
            "alt": element.get("alt"),
            "title": element.get("title")
        })
