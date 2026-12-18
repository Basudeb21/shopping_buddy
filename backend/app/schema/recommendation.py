
from pydantic import BaseModel, Field

from app.schema.product_listing import ProductListing


class ProductRecommendation(BaseModel):
    product_id: str = Field(
        description="ID of the original scraped product."
    )

    rank: int = Field(
        ge=1,
        le=3,
        description="Recommendation rank, from 1 to 3."
    )

    product: ProductListing = Field(
        description="Original product details from the scraped dataset."
    )

    relevance_score: int = Field(
        ge=0,
        le=100,
        description="How closely the product matches the user's requirements."
    )

    matched_requirements: list[str] = Field(
        default_factory=list,
        description="User requirements satisfied by this product."
    )

    missing_information: list[str] = Field(
        default_factory=list,
        description="Important product information unavailable in the listing."
    )

    warnings: list[str] = Field(
        default_factory=list,
        description="Potential issues or things the user should verify."
    )

    reason: str = Field(
        description="AI-generated explanation of why this product is recommended."
    )


class RecommendationResult(BaseModel):
    total: int = Field(
        ge=0,
        le=3,
        description="Total number of recommended products."
    )

    items: list[ProductRecommendation] = Field(
        default_factory=list,
        max_length=3,
        description="Up to three ranked product recommendations."
    )
