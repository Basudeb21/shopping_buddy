
from decimal import Decimal

from app.scraping.normalizer import normalize_json_ld
from app.schema.product_listing import ProductListing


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
    "aggregateRating": {
        "@type": "AggregateRating",
        "ratingValue": "4.7",
        "reviewCount": "1250"
    },
    "image": "https://example.com/s25.jpg",
    "url": "https://example.com/s25"
}


def main():
    product = normalize_json_ld(
        sample_product,
        platform="TestStore"
    )

    assert product is not None
    assert isinstance(product, ProductListing)

    print("Validated ProductListing:\n")
    print(product.model_dump())

    assert product.title == "Samsung Galaxy S25"
    assert product.price == Decimal("74999")
    assert product.currency == "INR"
    assert product.rating == 4.7
    assert product.review_count == 1250
    assert product.platform == "TestStore"

    print("\nAll integration tests passed!")


if __name__ == "__main__":
    main()
