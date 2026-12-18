
from decimal import Decimal

from app.scraping.normalizer import normalize_json_ld


sample_product = {
    "@context": "https://schema.org",
    "@type": "Product",
    "name": "Samsung Galaxy S25",
    "brand": {
        "@type": "Brand",
        "name": "Samsung"
    },
    "model": "SM-S931B",
    "description": "Samsung flagship smartphone",
    "offers": {
        "@type": "Offer",
        "price": "74999",
        "priceCurrency": "INR"
    },
    "image": "https://example.com/s25.jpg",
    "url": "https://example.com/s25"
}


def main():
    product = normalize_json_ld(sample_product)

    print("Normalized product:\n")
    print(product)

    assert product is not None
    assert product["title"] == "Samsung Galaxy S25"
    assert product["brand"] == "Samsung"
    assert product["price"] == Decimal("74999")
    assert product["currency"] == "INR"

    print("\nAll tests passed!")


if __name__ == "__main__":
    main()
