
from typing import Literal

from pydantic import BaseModel, Field


class ProductSearchRequest(BaseModel):
    query: str = Field(min_length=1)

    platforms: list[
        Literal["flipkart", "amazon", "meesho"]
    ] = Field(min_length=1)

    category: str | None = None

    max_results_per_platform: int = Field(
        default=10,
        ge=1,
        le=100
    )

    required_attributes: dict[str, str] = Field(
        default_factory=dict
    )
