
import json
import re
from decimal import Decimal, InvalidOperation
from typing import Any

from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field

from app.config.settings import settings
from app.schema.product import ProductMetaData
from app.schema.product_listing import ProductListing
from app.schema.recommendation import (
    ProductRecommendation,
    RecommendationResult,
)


# =========================================================
# CONFIGURATION
# =========================================================

BATCH_SIZE = 5
BATCH_SHORTLIST_SIZE = 3
FINAL_RECOMMENDATION_COUNT = 3

ACCESSORY_PATTERNS = [
    r"\bback\s*covers?\b",
    r"\bcases?\b",
    r"\btempered\s*glass\b",
    r"\bscreen\s*guards?\b",
    r"\bscreen\s*protectors?\b",
    r"\bdisplay\s*protectors?\b",
    r"\bmobile\s*covers?\b",
    r"\bphone\s*covers?\b",
    r"\bchargers?\b",
    r"\badapters?\b",
    r"\bcharging\s*cables?\b",
    r"\bdata\s*cables?\b",
    r"\bphone\s*holders?\b",
    r"\bmobile\s*stands?\b",
    r"\bphone\s*stands?\b",
    r"\blens\s*protectors?\b",
    r"\bskin\s*stickers?\b",
]

SMARTPHONE_CATEGORY_TERMS = {
    "smartphone",
    "smartphones",
    "smart phone",
    "smart phones",
    "mobile phone",
    "mobile phones",
    "mobiles",
    "handset",
    "handsets",
}

ACCESSORY_CATEGORY_TERMS = {
    "mobile cases",
    "mobile cases covers",
    "cases covers",
    "phone accessories",
    "mobile accessories",
    "screen protectors",
    "tempered glass",
    "mobile covers",
}


# =========================================================
# LIGHTWEIGHT LLM RESPONSE SCHEMA
# =========================================================

class CandidateSelection(BaseModel):

    product_id: str

    relevance_score: int = Field(
        ge=0,
        le=100
    )

    matched_requirements: list[str] = Field(
        default_factory=list
    )

    missing_information: list[str] = Field(
        default_factory=list
    )

    warnings: list[str] = Field(
        default_factory=list
    )

    reason: str


class CandidateRankingResult(BaseModel):

    items: list[CandidateSelection] = Field(
        default_factory=list
    )


# =========================================================
# LLM PROMPTS
# =========================================================

BATCH_SYSTEM_PROMPT = """
You are an expert ecommerce product evaluation agent.

You receive shopping requirements and a small batch of
product candidates.

Your task is to identify the BEST THREE suitable products
from this batch.

RULES:

1. Prefer exact requested product/model matches.
2. Prefer products matching requested specifications.
3. Prefer the requested brand.
4. Respect the user's budget.
5. Consider price, ratings and review counts.
6. Consider overall value for money.
7. Missing information must not be assumed.
8. Never invent product information.
9. Never select accessories or unrelated products.
10. Return at most THREE candidates.
11. Preserve the exact product_id supplied in the input.
12. Rank the best candidate first.

RELEVANCE PRIORITY:

- Exact requested model.
- Exact model with incomplete specifications.
- Same brand and category alternatives.
- Other relevant category alternatives.

Return concise reasons based only on supplied information.

Return only the required structured output.
"""


FINAL_SYSTEM_PROMPT = """
You are an expert ecommerce product recommendation agent.

You receive shopping requirements and candidates that
were shortlisted from multiple product batches.

Your task is to select the GLOBAL BEST THREE products.

IMPORTANT:

- Compare all supplied candidates.
- Do not simply select the first three.
- Return exactly three when at least three suitable
  candidates exist.
- Return fewer only when fewer than three suitable
  candidates exist.
- Never invent product IDs or product information.
- Preserve the exact product_id from the input.
- Never select unrelated products or accessories.

RANKING PRIORITY:

1. Exact requested model with matching specifications.
2. Exact requested model with incomplete specifications.
3. Same brand and category alternatives.
4. Other relevant category alternatives.

Within each priority, evaluate:

- Requested specifications.
- Brand preference.
- Budget.
- Price and value for money.
- Ratings.
- Review counts.
- Listing completeness.

Missing specifications are unknown, not automatically
matching or failing.

Write concise reasons for the final recommendations.

Return the products in best-to-worst order.
Return only the required structured output.
"""


# =========================================================
# LLM INITIALIZATION
# =========================================================

llm = ChatOllama(
    model=settings.LLM_MODEL,
    base_url=settings.OLLAMA_BASE_URL,
    temperature=0,
    reasoning=settings.LLM_REASONING,
    streaming=False,
)

ranking_llm = llm.with_structured_output(
    CandidateRankingResult
)


# =========================================================
# RECOMMENDATION AGENT
# =========================================================

class ProductRecommendationAgent:

    # -----------------------------------------------------
    # 1. NORMALIZE TEXT
    # -----------------------------------------------------

    @staticmethod
    def normalize(value):

        value = str(value or "").lower()

        value = re.sub(
            r"[^a-z0-9]+",
            " ",
            value
        )

        return " ".join(value.split())

    # -----------------------------------------------------
    # 2. SAFE TEXT CONVERSION
    # -----------------------------------------------------

    @staticmethod
    def short_text(value, limit=250):

        if value is None:
            return ""

        if isinstance(value, (dict, list)):
            value = json.dumps(
                value,
                ensure_ascii=False,
                default=str
            )

        value = str(value).strip()

        if len(value) > limit:
            value = value[:limit] + "..."

        return value

    # -----------------------------------------------------
    # 3. EXTRACT CATEGORY
    # -----------------------------------------------------

    @staticmethod
    def get_product_category(product):

        attributes = product.attributes or {}

        category = attributes.get("category", "")

        if isinstance(category, str):
            return category.lower().strip()

        return ""

    # -----------------------------------------------------
    # 4. DETECT ACCESSORIES
    # -----------------------------------------------------

    def is_accessory(self, product):

        title = self.normalize(product.title)

        category = self.normalize(
            self.get_product_category(product)
        )

        for accessory_category in ACCESSORY_CATEGORY_TERMS:

            if accessory_category in category:
                return True

        for pattern in ACCESSORY_PATTERNS:

            if re.search(
                pattern,
                title,
                re.IGNORECASE
            ):
                return True

        return False

    # -----------------------------------------------------
    # 5. VALIDATE CATEGORY
    # -----------------------------------------------------

    def is_valid_category(
        self,
        requirements,
        product
    ):

        requested_category = self.normalize(
            requirements.category
        )

        category = self.normalize(
            self.get_product_category(product)
        )

        title = self.normalize(product.title)

        if "smartphone" in requested_category:

            if any(
                term in category
                for term in ACCESSORY_CATEGORY_TERMS
            ):
                return False

            if any(
                term in category
                for term in SMARTPHONE_CATEGORY_TERMS
            ):
                return True

            if any(
                term in title
                for term in SMARTPHONE_CATEGORY_TERMS
            ):
                return True

            # Missing category metadata is not enough
            # to reject a potential product.
            # The LLM evaluates its actual identity.
            return True

        return True

    # -----------------------------------------------------
    # 6. CHECK BUDGET
    # -----------------------------------------------------

    @staticmethod
    def is_within_budget(requirements, product):

        try:

            price = Decimal(str(product.price))

            if requirements.min_price is not None:

                minimum = Decimal(
                    str(requirements.min_price)
                )

                if price < minimum:
                    return False

            if requirements.max_price is not None:

                maximum = Decimal(
                    str(requirements.max_price)
                )

                if price > maximum:
                    return False

            return True

        except (
            InvalidOperation,
            ValueError,
            TypeError
        ):

            return False

    # -----------------------------------------------------
    # 7. PYTHON PRODUCT FILTERING
    # -----------------------------------------------------

    def filter_products(
        self,
        requirements,
        products
    ):

        valid_products = []
        rejected_products = []

        seen_products = set()

        for product in products:

            product_id = product.product_id

            rejection_reason = None

            if product_id and product_id in seen_products:

                rejection_reason = "Duplicate product listing."

            elif self.is_accessory(product):

                rejection_reason = (
                    "Accessory, not the requested product."
                )

            elif not self.is_valid_category(
                requirements,
                product
            ):

                rejection_reason = (
                    "Incorrect product category."
                )

            elif not self.is_within_budget(
                requirements,
                product
            ):

                rejection_reason = (
                    "Outside the requested budget."
                )

            if rejection_reason:

                rejected_products.append({
                    "product_id": product_id,
                    "title": product.title,
                    "reason": rejection_reason,
                })

                continue

            if product_id:
                seen_products.add(product_id)

            valid_products.append(product)

        return valid_products, rejected_products

    # -----------------------------------------------------
    # 8. COMPACT REQUIREMENTS
    # -----------------------------------------------------

    def compact_requirements(self, requirements):

        data = requirements.model_dump(
            mode="json"
        )

        return {
            "name": data.get("name"),
            "category": data.get("category"),
            "min_price": data.get("min_price"),
            "max_price": data.get("max_price"),
            "preferred_brands": data.get("preferred_brands", []),
            "color": data.get("color", []),
            "size": data.get("size"),
            "additional_data": data.get("additional_data", {}),
        }

    # -----------------------------------------------------
    # 9. COMPACT PRODUCT DATA
    # -----------------------------------------------------

    def compact_product(self, product):

        attributes = product.attributes or {}

        # Keep relevant attributes without sending the
        # entire scraped product object to the LLM.
        compact_attributes = {}

        useful_keys = {
            "category",
            "specifications",
            "features",
            "ram",
            "storage",
            "color",
            "model",
            "brand",
            "processor",
            "display",
            "battery",
            "camera",
            "operating_system",
        }

        for key, value in attributes.items():

            normalized_key = self.normalize(key)

            if normalized_key in useful_keys:

                compact_attributes[key] = self.short_text(
                    value,
                    limit=350
                )

        return {
            "product_id": product.product_id,
            "title": self.short_text(
                product.title,
                200
            ),
            "brand": self.short_text(
                product.brand,
                60
            ),
            "model": self.short_text(
                product.model,
                80
            ),
            "description": self.short_text(
                product.description,
                180
            ),
            "price": str(product.price),
            "original_price": (
                str(product.original_price)
                if product.original_price is not None
                else None
            ),
            "currency": product.currency,
            "rating": product.rating,
            "review_count": product.review_count,
            "seller": self.short_text(
                product.seller,
                60
            ),
            "availability": self.short_text(
                product.availability,
                60
            ),
            "attributes": compact_attributes,
        }

    # -----------------------------------------------------
    # 10. CALL LLM FOR ONE BATCH
    # -----------------------------------------------------

    def rank_batch(
        self,
        requirements_data,
        products
    ):

        compact_products = [
            self.compact_product(product)
            for product in products
        ]

        messages = [
            ("system", BATCH_SYSTEM_PROMPT),
            (
                "human",
                "SHOPPING REQUIREMENTS:\n"
                f"{json.dumps(requirements_data, ensure_ascii=False)}"
                "\n\nPRODUCT CANDIDATES:\n"
                f"{json.dumps(compact_products, ensure_ascii=False)}"
                "\n\nSelect the best three candidates from this batch."
            ),
        ]

        return ranking_llm.invoke(messages)

    # -----------------------------------------------------
    # 11. FINAL GLOBAL RANKING
    # -----------------------------------------------------

    def rank_final_candidates(
        self,
        requirements_data,
        candidates
    ):

        compact_products = [
            self.compact_product(product)
            for product in candidates
        ]

        messages = [
            ("system", FINAL_SYSTEM_PROMPT),
            (
                "human",
                "SHOPPING REQUIREMENTS:\n"
                f"{json.dumps(requirements_data, ensure_ascii=False)}"
                "\n\nSHORTLISTED PRODUCT CANDIDATES:\n"
                f"{json.dumps(compact_products, ensure_ascii=False)}"
                "\n\nSelect the global best three products."
            ),
        ]

        return ranking_llm.invoke(messages)

    # -----------------------------------------------------
    # 12. MAIN RECOMMENDATION WORKFLOW
    # -----------------------------------------------------

    def recommend(
        self,
        requirements: ProductMetaData,
        products: list[ProductListing]
    ) -> RecommendationResult:

        if not products:

            return RecommendationResult(
                total=0,
                items=[]
            )

        # -------------------------------------------------
        # STEP 1: PYTHON VALIDATION
        # -------------------------------------------------

        valid_products, rejected_products = (
            self.filter_products(
                requirements,
                products
            )
        )

        print("\nRecommendation Product Validation")
        print("---------------------------------")
        print(f"Total products: {len(products)}")
        print(f"Valid candidates: {len(valid_products)}")
        print(f"Initially rejected: {len(rejected_products)}")

        # Product IDs are required by the recommendation schema.
        candidates = [
            product
            for product in valid_products
            if product.product_id
        ]

        print(
            "Candidates without product IDs: "
            f"{len(valid_products) - len(candidates)}"
        )

        if not candidates:

            return RecommendationResult(
                total=0,
                items=[]
            )

        # -------------------------------------------------
        # STEP 2: PREPARE REQUIREMENTS
        # -------------------------------------------------

        requirements_data = self.compact_requirements(
            requirements
        )

        # -------------------------------------------------
        # STEP 3: PROCESS SMALL BATCHES
        # -------------------------------------------------

        shortlisted_ids = set()

        shortlisted_products = []

        total_batches = (
            len(candidates) + BATCH_SIZE - 1
        ) // BATCH_SIZE

        print("\nStarting batch-based AI ranking")
        print("--------------------------------")
        print(f"Batch size: {BATCH_SIZE}")
        print(f"Total batches: {total_batches}")

        for batch_number, start in enumerate(
            range(0, len(candidates), BATCH_SIZE),
            start=1
        ):

            batch = candidates[
                start:start + BATCH_SIZE
            ]

            print(
                f"\nProcessing batch "
                f"{batch_number}/{total_batches} "
                f"({len(batch)} products)"
            )

            batch_result = self.rank_batch(
                requirements_data,
                batch
            )

            batch_product_map = {
                product.product_id: product
                for product in batch
            }

            selected_count = 0

            for selection in batch_result.items:

                product_id = selection.product_id

                # Reject IDs that were not in this batch.
                if product_id not in batch_product_map:
                    continue

                if product_id in shortlisted_ids:
                    continue

                shortlisted_ids.add(product_id)

                shortlisted_products.append(
                    batch_product_map[product_id]
                )

                selected_count += 1

                if selected_count >= BATCH_SHORTLIST_SIZE:
                    break

            print(
                f"Shortlisted from batch: {selected_count}"
            )

        # -------------------------------------------------
        # STEP 4: HANDLE EMPTY SHORTLIST
        # -------------------------------------------------

        if not shortlisted_products:

            print("\nLLM returned no valid candidates.")

            return RecommendationResult(
                total=0,
                items=[]
            )

        print("\nBatch Ranking Completed")
        print("-----------------------")
        print(
            f"Shortlisted candidates: "
            f"{len(shortlisted_products)}"
        )

        # -------------------------------------------------
        # STEP 5: FINAL GLOBAL RANKING
        # -------------------------------------------------

        print("\nRunning final global ranking...")

        final_result = self.rank_final_candidates(
            requirements_data,
            shortlisted_products
        )

        # -------------------------------------------------
        # STEP 6: RESTORE ORIGINAL PRODUCT DATA
        # -------------------------------------------------

        original_products = {
            product.product_id: product
            for product in shortlisted_products
        }

        final_recommendations = []

        seen_ids = set()

        for selection in final_result.items:

            product_id = selection.product_id

            if product_id not in original_products:
                continue

            if product_id in seen_ids:
                continue

            original_product = original_products[product_id]

            recommendation = ProductRecommendation(
                product_id=product_id,
                rank=len(final_recommendations) + 1,
                product=original_product,
                relevance_score=selection.relevance_score,
                matched_requirements=selection.matched_requirements,
                missing_information=selection.missing_information,
                warnings=selection.warnings,
                reason=selection.reason,
            )

            final_recommendations.append(
                recommendation
            )

            seen_ids.add(product_id)

            if len(final_recommendations) >= FINAL_RECOMMENDATION_COUNT:
                break

        # -------------------------------------------------
        # STEP 7: FINAL RESULT
        # -------------------------------------------------

        recommended_ids = {
            recommendation.product_id
            for recommendation in final_recommendations
        }

        not_selected = [
            product
            for product in candidates
            if product.product_id not in recommended_ids
        ]

        print("\nFinal Recommendation Result")
        print("---------------------------")
        print(f"Total candidates: {len(candidates)}")
        print(f"Shortlisted candidates: {len(shortlisted_products)}")
        print(f"Recommended: {len(final_recommendations)}")
        print(f"Rejected/not selected: {len(not_selected)}")

        for recommendation in final_recommendations:

            print(
                f"\n#{recommendation.rank} "
                f"{recommendation.product.title}"
            )

            print(
                f"Price: {recommendation.product.price}"
            )

            print(
                f"Score: {recommendation.relevance_score}"
            )

            print(
                f"Reason: {recommendation.reason}"
            )

        return RecommendationResult(
            total=len(final_recommendations),
            items=final_recommendations
        )
