
from langchain.agents import create_agent
from langchain_ollama import ChatOllama


# 1. Initialize the LLM
llm = ChatOllama(
    model="qwen3.5:9b",
    temperature=0
)


# 2. Create a tool
def check_product_price(product_name: str) -> str:
    """Check the price of a product."""

    prices = {
        "iphone 16": 59999,
        "samsung s25": 64999,
        "oneplus 13": 69999
    }

    price = prices.get(product_name.lower())

    if price is None:
        return "Product price not found."

    return f"{product_name} costs ₹{price}"


# 3. Create the agent
agent = create_agent(
    model=llm,
    tools=[check_product_price],
    system_prompt="""
    You are a shopping assistant.

    Help users research products.
    Use the price checking tool when users
    ask for a product's price.

    Never invent product prices.
    """
)


# 4. Run the agent
response = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": "What is the price of iPhone 16?"
        }
    ]
})


# 5. Display the response
print(response["messages"][-1].content)
