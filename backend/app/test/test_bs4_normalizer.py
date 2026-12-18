
from decimal import Decimal

from app.scraping.normalizer import normalize_html_product
from app.schema.product_listing import ProductListing


sample_product = {
    "title": "Samsung Galaxy S25",
    "price": "₹74,999.00",
    "rating": "Five",
    "product_url": "https://example.com/samsung-s25",
    "image_url": "https://example.com/s25.jpg"
}


def main():
    product = normalize_html_product(
        sample_product,
        platform="TestStore"
    )

    assert product is not None
    assert isinstance(product, ProductListing)

    assert product.title == "Samsung Galaxy S25"
    assert product.price == Decimal("74999.00")
    assert product.currency == "INR"
    assert product.rating == 5

    print("Validated ProductListing:")
    print(product.model_dump())

    # Verify GBP is not incorrectly converted to INR.
    gbp_product = sample_product.copy()
    gbp_product["price"] = "£51.77"

    assert normalize_html_product(
        gbp_product,
        platform="BooksToScrape"
    ) is None

    print("\nAll tests passed!")


if __name__ == "__main__":
    main()
