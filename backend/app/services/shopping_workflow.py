
import asyncio
import json
from pathlib import Path

from app.agents.web_scraping_agent import WebScrapingAgent
from app.agents.product_matching_agent import ProductMatchingAgent
from app.agents.search_query_agent import SearchQueryAgent
from app.agents.product_recommendation_agent import ProductRecommendationAgent

from app.connectors.flipkart import (
    FlipkartConnector,
    FlipkartSearchProvider
)
from app.connectors.amazon import (
    AmazonConnector,
    AmazonSearchProvider
)
from app.connectors.meesho import (
    MeeshoConnector,
    MeeshoSearchProvider
)

from app.schema.search_request import ProductSearchRequest


BASE_DIR = Path(__file__).resolve().parents[2]
OUTPUT_FILE = BASE_DIR / "output" / "matched_products.json"

PLATFORMS = ["flipkart", "amazon", "meesho"]


async def search_and_match(product_data, progress_callback=None):

    async def notify(event):
        if progress_callback:
            await progress_callback(event)

    # =========================================
    # 1. GENERATE SEARCH QUERIES
    # =========================================

    print("\nGenerating search queries...")

    await notify({
        "type": "status",
        "message": "Generating search queries..."
    })

    query_agent = SearchQueryAgent()

    query_result = await asyncio.to_thread(
        query_agent.generate_queries,
        product_data
    )

    search_queries = [
        query_result.primary_query,
        *query_result.alternative_queries
    ]

    search_queries = list(dict.fromkeys(
        query.strip()
        for query in search_queries
        if query and query.strip()
    ))

    print("\nGenerated Search Queries:")

    for index, query in enumerate(search_queries, start=1):
        print(f"Q{index}: {query}")

    await notify({
        "type": "search_queries_generated",
        "queries": search_queries
    })

    # =========================================
    # 2. INITIALIZE SCRAPING AGENT
    # =========================================

    scraping_agent = WebScrapingAgent(
        connectors={
            "flipkart": FlipkartConnector(
                provider=FlipkartSearchProvider()
            ),
            "amazon": AmazonConnector(
                provider=AmazonSearchProvider()
            ),
            "meesho": MeeshoConnector(
                provider=MeeshoSearchProvider()
            )
        }
    )

    products = []
    successful_query = None
    search_attempts = []

    # =========================================
    # 3. SEQUENTIAL SEARCH FALLBACK
    # =========================================

    for index, query in enumerate(search_queries, start=1):

        print(f"\nSearching with Q{index}: {query}")

        await notify({
            "type": "search_progress",
            "query": query,
            "attempt": index,
            "total_attempts": len(search_queries),
            "message": f"Searching products using query: {query}"
        })

        request = ProductSearchRequest(
            query=query,
            platforms=PLATFORMS,
            max_results_per_platform=10
        )

        search_results = await scraping_agent.search(request)

        current_products = []
        platform_summary = {}

        for platform, platform_result in search_results.items():

            if platform_result["status"] == "success":

                platform_products = platform_result["products"]

                current_products.extend(platform_products)

                platform_summary[platform] = {
                    "status": "success",
                    "products_found": len(platform_products)
                }

                print(
                    f"{platform.title()}: "
                    f"{len(platform_products)} products retrieved"
                )

            else:

                error = platform_result.get(
                    "error",
                    "Unknown error"
                )

                platform_summary[platform] = {
                    "status": platform_result["status"],
                    "error": error,
                    "products_found": 0
                }

                print(
                    f"{platform.title()} search failed: {error}"
                )

        search_attempts.append({
            "query": query,
            "platforms": platform_summary,
            "products_found": len(current_products)
        })

        await notify({
            "type": "platform_results",
            "query": query,
            "platforms": platform_summary,
            "products_found": len(current_products)
        })

        if current_products:

            products = current_products
            successful_query = query

            print(f"\nSuccessful query: {successful_query}")
            print(f"Combined products: {len(products)}")

            break

    # =========================================
    # 4. HANDLE ZERO RESULTS
    # =========================================

    if not products:

        print("\nNo products found using any generated query.")

        result = {
            "query": product_data.name,
            "search_queries": search_queries,
            "search_attempts": search_attempts,
            "platforms": PLATFORMS,
            "status": "no_results",
            "total_found": 0,
            "all_products": [],
            "recommendations_status": "skipped",
            "recommendations": {
                "total": 0,
                "items": []
            }
        }

        save_results(result)

        await notify({
            "type": "search_completed",
            "status": "no_results",
            "total_found": 0,
            "results": result
        })

        return result

    # =========================================
    # 5. PRODUCT MATCHING
    # =========================================

    print(f"\nTotal products retrieved: {len(products)}")

    print("\nMatching products against your requirements...")

    await notify({
        "type": "matching_started",
        "total_products": len(products),
        "message": "Matching products against your requirements..."
    })

    matching_agent = ProductMatchingAgent()

    matching_results = await asyncio.to_thread(
        matching_agent.match_products,
        requirements=product_data,
        products=products
    )

    categories = {
        "strong_match": [],
        "alternative": [],
        "unverified": [],
        "rejected": []
    }

    all_products = []

    for product, matching in zip(products, matching_results):

        product_json = product.model_dump(mode="json")

        product_json["matching"] = {
            "status": matching["status"],
            "match_score": matching["match_score"],
            "confidence": matching["confidence"],
            "checks": matching["checks"]
        }

        all_products.append(product_json)

        categories[matching["status"]].append(product_json)

    # =========================================
    # 6. SORT PRODUCTS
    # =========================================

    all_products.sort(
        key=lambda item: item["matching"]["match_score"],
        reverse=True
    )

    for category in categories:

        categories[category].sort(
            key=lambda item: item["matching"]["match_score"],
            reverse=True
        )

    # =========================================
    # 7. PREPARE SEARCH RESULTS
    # =========================================

    result = {
        "query": product_data.name,
        "successful_search_query": successful_query,
        "search_queries": search_queries,
        "search_attempts": search_attempts,
        "category": product_data.category,
        "platforms": PLATFORMS,
        "status": "success",
        "total_found": len(products),

        "total_strong_matches": len(categories["strong_match"]),
        "total_alternatives": len(categories["alternative"]),
        "total_unverified": len(categories["unverified"]),
        "total_rejected": len(categories["rejected"]),

        "strong_matches": categories["strong_match"],
        "alternatives": categories["alternative"],
        "unverified_products": categories["unverified"],
        "rejected_products": categories["rejected"],

        "all_products": all_products,

        "recommendations_status": "pending",
        "recommendations": {
            "total": 0,
            "items": []
        }
    }

    save_results(result)

    # =========================================
    # 8. DISPLAY SEARCH SUMMARY
    # =========================================

    print("\n========================================")
    print("          SEARCH SUMMARY")
    print("========================================")

    print(f"Successful query: {successful_query}")
    print(f"Products found: {len(products)}")
    print(f"Strong matches: {len(categories['strong_match'])}")
    print(f"Alternatives: {len(categories['alternative'])}")
    print(f"Unverified: {len(categories['unverified'])}")
    print(f"Rejected: {len(categories['rejected'])}")

    print("\nPlatform Summary:")

    for platform in PLATFORMS:

        platform_products = [
            product for product in products
            if product.platform.lower() == platform
        ]

        print(
            f"{platform.title()}: "
            f"{len(platform_products)} products"
        )

    print("\nRanked Products:")

    for item in all_products:

        matching = item["matching"]

        print(
            f"\n[{item['platform']}] {item['title']}"
            f"\nPrice: ₹{item['price']}"
            f"\nStatus: {matching['status']}"
            f"\nScore: {matching['match_score']}/100"
            f"\nConfidence: {matching['confidence']}%"
        )

    print("\nSearch results saved successfully!")
    print(f"Output: {OUTPUT_FILE}")

    # =========================================
    # 9. SEND SEARCH RESULTS TO FRONTEND
    # =========================================

    await notify({
        "type": "search_completed",
        "status": "success",
        "total_found": len(products),
        "total_strong_matches": len(categories["strong_match"]),
        "total_alternatives": len(categories["alternative"]),
        "total_unverified": len(categories["unverified"]),
        "total_rejected": len(categories["rejected"]),
        "results": result
    })

    # =========================================
    # 10. GENERATE AI RECOMMENDATIONS
    # =========================================

    print("\n========================================")
    print("       AI RECOMMENDATION AGENT")
    print("========================================")

    await notify({
        "type": "recommendations_started",
        "message": "AI is analysing products and finding the best recommendations...",
        "total_products": len(products)
    })

    try:

        recommendation_agent = ProductRecommendationAgent()

        recommendation_result = await asyncio.to_thread(
            recommendation_agent.recommend,
            requirements=product_data,
            products=products
        )

        recommendations = recommendation_result.model_dump(
            mode="json"
        )

        result["recommendations"] = recommendations
        result["recommendations_status"] = "success"

        save_results(result)

        print("\nAI Recommendations:")

        for item in recommendations["items"]:

            print(
                f"\nRank: #{item['rank']}"
                f"\nProduct: {item['product']['title']}"
                f"\nPrice: ₹{item['product']['price']}"
                f"\nRelevance: {item['relevance_score']}/100"
                f"\nReason: {item['reason']}"
            )

        await notify({
            "type": "recommendations_completed",
            "status": "success",
            "recommendations": recommendations
        })

    except Exception as error:

        print("\nRecommendation generation failed:")
        print(str(error))

        result["recommendations_status"] = "failed"

        result["recommendations_error"] = str(error)

        save_results(result)

        await notify({
            "type": "recommendations_completed",
            "status": "failed",
            "error": str(error),
            "recommendations": {
                "total": 0,
                "items": []
            }
        })

    return result


# =============================================
# SAVE RESULTS
# =============================================

def save_results(result):

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:

        json.dump(
            result,
            file,
            indent=4,
            ensure_ascii=False
        )


# =============================================
# PUBLIC WORKFLOW ENTRY POINT
# =============================================

def run_shopping_workflow(product_data):

    return asyncio.run(search_and_match(product_data))
