
from app.scraping.structured_data import extract_json_ld


sample_html = """
<html>
<head>
    <script type="application/ld+json">
    {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": "Samsung Galaxy S25",
        "brand": {
            "@type": "Brand",
            "name": "Samsung"
        },
        "offers": {
            "@type": "Offer",
            "price": "74999",
            "priceCurrency": "INR"
        }
    }
    </script>
</head>
<body>
    <h1>Samsung Galaxy S25</h1>
</body>
</html>
"""


def main():
    data = extract_json_ld(sample_html)

    print("Structured data blocks:", len(data))

    for item in data:
        print("\nExtracted data:")
        print(item)

    assert len(data) == 1
    assert data[0]["name"] == "Samsung Galaxy S25"
    assert data[0]["offers"]["priceCurrency"] == "INR"

    print("\nAll tests passed!")


if __name__ == "__main__":
    main()
