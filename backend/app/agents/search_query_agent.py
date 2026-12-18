
import json

from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field

from app.config.settings import settings
from app.schema.product import ProductMetaData


class SearchQueryResult(BaseModel):
    primary_query: str = Field(
        description="Best concise search query for an ecommerce marketplace."
    )

    alternative_queries: list[str] = Field(
        default_factory=list,
        description="Two or three alternative search queries."
    )


SYSTEM_PROMPT = """
You are an ecommerce search query generation agent.

Your task is to convert shopping requirements into effective
search queries for ecommerce marketplaces like Flipkart.

Rules:
1. Generate short, natural product search queries.
2. Prioritize product name, brand, model and important specifications.
3. Use recipient age, interests and gender when relevant for gifts.
4. Do not include budget in search queries.
5. Do not invent brands, models or specifications.
6. Generate one primary query and up to three alternatives.
7. Avoid unnecessarily long sentences.
"""


llm = ChatOllama(
    model=settings.LLM_MODEL,
    base_url=settings.OLLAMA_BASE_URL,
    temperature=0,
    reasoning=settings.LLM_REASONING,
    streaming=False
)

structured_llm = llm.with_structured_output(SearchQueryResult)


class SearchQueryAgent:

    def generate_queries(
        self,
        product_data: ProductMetaData
    ) -> SearchQueryResult:

        metadata = product_data.model_dump()

        messages = [
            ("system", SYSTEM_PROMPT),
            (
                "human",
                f"Generate ecommerce search queries from these requirements:\n"
                f"{json.dumps(metadata, indent=2, ensure_ascii=False)}"
            )
        ]

        return structured_llm.invoke(messages)
