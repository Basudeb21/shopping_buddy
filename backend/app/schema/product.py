# app\schema\product.py
from typing import Any
from pydantic import BaseModel, Field, model_validator


class ProductMetaData(BaseModel):
    name: str = Field(
        description="Name of the product the user wants to purchase."
    )

    category: str = Field(
        description="Product category, such as smartphone, laptop, or shoes."
    )

    min_price: float | None = Field(
        default=None,
        description="Minimum shopping budget in INR."
    )

    max_price: float | None = Field(
        default=None,
        description="Maximum shopping budget in INR."
    )

    color: list[str] = Field(
        default_factory=list,
        description="List of acceptable product colors."
    )

    preferred_brands: list[str] = Field(
        default_factory=list,
        description="List of brands preferred by the user."
    )

    size: str | None = Field(
        default=None,
        description="Preferred product size, where applicable."
    )

    additional_data: dict[str, Any] = Field(
        default_factory=dict,
        description="Additional product specifications and requirements."
    )

    @model_validator(mode="after")
    def validate_price_range(self):
        if (
            self.min_price is not None
            and self.max_price is not None
            and self.min_price > self.max_price
        ):
            raise ValueError("min_price cannot be greater than max_price")

        return self