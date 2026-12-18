
from app.agents.search_query_agent import SearchQueryAgent
from app.schema.product import ProductMetaData


product = ProductMetaData(
    name="child birthday gift",
    category="CHILDREN'S GIFTS",
    max_price=500,
    additional_data={
        "recipient_age": 6,
        "gift_type_preference": "toy",
        "gender_preference": "male"
    }
)

agent = SearchQueryAgent()
result = agent.generate_queries(product)

print("\nPrimary query:", result.primary_query)
print("\nAlternative queries:")

for query in result.alternative_queries:
    print("-", query)
