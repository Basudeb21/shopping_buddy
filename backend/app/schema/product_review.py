from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class ProductReview(BaseModel):

    platform: Literal["Amazon", "Flipkart", "Meesho"]

    product_id: str | None = None
    review_id: str | None = None

    review_title: str | None = None
    review_text: str

    rating: float | None = Field(
        default=None,
        ge=0,
        le=5
    )

    review_date: date | None = None

    verified_purchase: bool | None = None

    sentiment: Literal[
        "positive",
        "negative",
        "neutral"
    ] | None = None

    sentiment_confidence: float | None = Field(
        default=None,
        ge=0,
        le=1
    )