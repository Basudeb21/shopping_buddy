
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field


class ProductListing(BaseModel):
    platform: str
    product_id: str | None = None

    title: str
    brand: str | None = None
    model: str | None = None
    description: str | None = None

    price: Decimal = Field(gt=0)
    original_price: Decimal | None = None
    currency: Literal["INR"] = "INR"

    rating: float | None = Field(default=None, ge=0, le=5)
    review_count: int | None = Field(default=None, ge=0)

    seller: str | None = None
    availability: str | None = None

    delivery_charge: Decimal | None = None

    product_url: str
    image_url: str | None = None

    attributes: dict = Field(default_factory=dict)

    scraped_at: datetime = Field(default_factory=datetime.now)
