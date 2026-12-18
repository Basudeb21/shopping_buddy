
from langchain_ollama import ChatOllama

from app.schema.product import ProductMetaData
from app.config.settings import settings

from app.prompt.system.product_understanding_system_prompt import (
    PRODUCT_UNDERSTANDING_SYSTEM_PROMPT
)

from app.prompt.system.product_question import question
from app.prompt.human.product_understanding import USER


llm = ChatOllama(
    model=settings.LLM_MODEL,
    base_url=settings.OLLAMA_BASE_URL,
    temperature=settings.LLM_TEMPERATURE,
    reasoning=settings.LLM_REASONING,
    streaming=settings.LLM_STREAMING
)

structured_llm = llm.with_structured_output(ProductMetaData)


def generate_question(
    field_name: str,
    description: str,
    required: bool,
    product_name: str = "",
    category: str = "",
    question_guidance: str = "",
    previous_answers: str = ""
) -> str:

    prompt = question(
        field_name=field_name,
        description=description,
        required=required,
        product_name=product_name,
        category=category,
        question_guidance=question_guidance,
        previous_answers=previous_answers
    )

    response = llm.invoke(prompt)

    return response.content.strip()


def understand_product(conversation: str) -> ProductMetaData:

    messages = [
        ("system", PRODUCT_UNDERSTANDING_SYSTEM_PROMPT),
        ("human", f"{USER}{conversation}")
    ]

    return structured_llm.invoke(messages)
