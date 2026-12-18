
from pydantic import BaseModel, Field


class RequirementField(BaseModel):
    field_name: str = Field(
        description=(
            "Field identifier. Use existing ProductMetaData field names "
            "for common fields, or a descriptive snake_case name for "
            "category-specific requirements."
        )
    )

    description: str = Field(
        description="What information needs to be collected."
    )

    required: bool = Field(
        description="Whether this information is essential for a useful recommendation."
    )

    question_guidance: str = Field(
        description="Guidance for generating a natural question for this field."
    )


class RequirementPlan(BaseModel):
    product_name: str = Field(
        description="The product or shopping item the user wants."
    )

    category: str = Field(
        description="The most specific reasonable product category."
    )

    requirements: list[RequirementField] = Field(
        description=(
            "Only relevant questions needed to understand the user's "
            "shopping requirements. Do not include irrelevant fields."
        )
    )
