
from app.agents.product_recommendation_agent import (
    ProductRecommendationAgent
)

from app.schema.product import ProductMetaData
from app.schema.product_listing import ProductListing


requirements = ProductMetaData(
    name="vivo Y400",
    category="SMARTPHONES",
    max_price=40000,
    preferred_brands=["vivo"],
    additional_data={
        "ram": "8GB",
        "storage": "128GB",
        "intended_usage": "general task"
    }
)


def create_product(
    product_id,
    title,
    price,
    platform,
    attributes=None,
    description=None
):

    return ProductListing(
        product_id=product_id,
        title=title,
        price=price,
        platform=platform,
        product_url=f"https://example.com/{product_id}",
        attributes=attributes or {},
        description=description
    )


products = [

    # Actual smartphone
    create_product(
        "phone_001",
        "vivo Y400 5G (Dynamic Green, 128 GB)",
        31991,
        "Flipkart"
    ),

    # Meesho back cover
    create_product(
        "cover_001",
        "Vivo Y400 5G Back Cover Protective Case",
        115,
        "Meesho",
        attributes={
            "category": "Mobile Cases & Covers"
        },
        description="Silicon protective back cover"
    ),

    # Tempered glass
    create_product(
        "glass_001",
        "Vivo Y400 Tempered Glass Screen Protector",
        199,
        "Amazon"
    ),

    # Unrelated product
    create_product(
        "laptop_001",
        "Dell Inspiron Laptop 15",
        35000,
        "Amazon"
    ),

    # Smartphone outside budget
    create_product(
        "phone_002",
        "vivo Y400 5G Premium Edition 128GB",
        45000,
        "Flipkart"
    )
]


def main():

    agent = ProductRecommendationAgent()

    valid_products, rejected_products = agent.filter_products(
        requirements,
        products
    )

    print("\n========== VALID PRODUCTS ==========")

    for product in valid_products:
        print(product.title)

    print("\n========== REJECTED PRODUCTS ==========")

    for product in rejected_products:
        print(
            f"{product['title']} -> {product['reason']}"
        )

    assert len(valid_products) == 1
    assert valid_products[0].product_id == "phone_001"

    assert len(rejected_products) == 4

    print("\nAll filtering tests passed!")


if __name__ == "__main__":
    main()
