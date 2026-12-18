
from langchain_ollama import ChatOllama

from app.config.settings import settings
from app.schema.requirement_plan import RequirementPlan
from app.prompt.system.requirement_planner import (
    REQUIREMENT_PLANNER_SYSTEM_PROMPT
)


llm = ChatOllama(
    model=settings.LLM_MODEL,
    base_url=settings.OLLAMA_BASE_URL,
    temperature=settings.LLM_TEMPERATURE,
    reasoning=settings.LLM_REASONING,
    streaming=settings.LLM_STREAMING
)

structured_planner = llm.with_structured_output(RequirementPlan)


def create_requirement_plan(user_request: str) -> RequirementPlan:

    messages = [
        ("system", REQUIREMENT_PLANNER_SYSTEM_PROMPT),
        (
            "human",
            f"""
            Analyze this shopping request and create
            an appropriate requirement plan.

            User request:
            {user_request}
            """
        )
    ]

    return structured_planner.invoke(messages)
