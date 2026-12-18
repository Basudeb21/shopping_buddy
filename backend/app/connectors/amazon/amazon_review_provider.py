
from typing import Any
from urllib.parse import urlencode

from bs4 import BeautifulSoup

from app.connectors.review_provider_base import BaseReviewProvider
from app.schema.product_listing import ProductListing
from app.schema.product_review import ProductReview
from app.scraping.http_client import fetch_html


class AmazonReviewProvider(BaseReviewProvider):

    BASE_URL = "https://www.amazon.in"

    async def fetch_reviews(
        self,
        product: ProductListing,
        max_reviews: int = 100
    ) -> list[dict[str, Any]]:

        if not product.product_id:
            raise ValueError("Amazon product ASIN is missing.")

        if max_reviews <= 0:
            return []

        asin = product.product_id

        params = {
            "ie": "UTF8",
            "reviewerType": "all_reviews",
            "pageNumber": 1
        }

        review_url = (
            f"{self.BASE_URL}/product-reviews/{asin}?"
            f"{urlencode(params)}"
        )

        html = await fetch_html(review_url)

        soup = BeautifulSoup(html, "lxml")
        page_title = (
            soup.title.get_text(strip=True).lower()
            if soup.title else ""
        )

        if "sign in" in page_title or "sign-in" in page_title:
            raise RuntimeError(
                "Amazon returned a sign-in page. "
                "Customer reviews are not accessible."
            )
        from pathlib import Path

        Path("amazon_reviews_debug.html").write_text(
            html,
            encoding="utf-8"
        )

        print("\n========== AMAZON REVIEW DEBUG ==========")
        print("HTML length:", len(html))
        print("Page title:", soup.title.get_text(strip=True) if soup.title else None)
        print("Review cards:", len(soup.select("div[data-hook='review']")))
        print("Review hooks:", len(soup.select("[data-hook]")))

        page_text = soup.get_text(" ", strip=True).lower()

        for indicator in [
            "robot check",
            "captcha",
            "access denied",
            "customer reviews",
            "no customer reviews",
            "sign in"
        ]:
            print(f"{indicator}: {indicator in page_text}")

        print("=========================================\n")

        # Detect restricted or unexpected responses.
        page_text = soup.get_text(" ", strip=True).lower()

        restricted_indicators = [
            "robot check",
            "captcha",
            "access denied",
            "sorry, we just need to make sure"
        ]

        if any(
            indicator in page_text
            for indicator in restricted_indicators
        ):
            raise RuntimeError(
                "Amazon restricted access to the review page."
            )

        reviews = []
        seen_review_ids = set()

        review_cards = soup.select(
            "div[data-hook='review']"
        )

        for card in review_cards:

            review_id = card.get("id")

            if review_id and review_id in seen_review_ids:
                continue

            title_element = card.select_one(
                "[data-hook='review-title']"
            )

            body_element = card.select_one(
                "[data-hook='review-body']"
            )

            rating_element = card.select_one(
                "[data-hook='review-star-rating']"
            )

            date_element = card.select_one(
                "[data-hook='review-date']"
            )

            verified_element = card.select_one(
                "[data-hook='avp-badge']"
            )

            review_title = (
                title_element.get_text(" ", strip=True)
                if title_element else None
            )

            review_text = (
                body_element.get_text(" ", strip=True)
                if body_element else ""
            )

            if not review_text:
                continue

            rating = None

            if rating_element:
                rating_text = rating_element.get_text(
                    " ",
                    strip=True
                )

                import re

                match = re.search(
                    r"(\d+(?:\.\d+)?)\s+out of\s+5",
                    rating_text,
                    re.IGNORECASE
                )

                if match:
                    rating = float(match.group(1))

            review_date = None

            if date_element:
                date_text = date_element.get_text(
                    " ",
                    strip=True
                )

                # Amazon dates may contain localized wording.
                # Leave unparsed dates as None rather than guessing.
                import re
                from datetime import date

                match = re.search(
                    r"(\d{1,2})\s+(\w+)\s+(\d{4})",
                    date_text
                )

                if match:
                    from dateutil import parser

                    try:
                        review_date = parser.parse(
                            match.group(0)
                        ).date()
                    except (ValueError, OverflowError):
                        review_date = None

            review = ProductReview(
                platform="Amazon",
                product_id=asin,
                review_id=review_id,
                review_title=review_title,
                review_text=review_text,
                rating=rating,
                review_date=review_date,
                verified_purchase=(
                    verified_element is not None
                )
            )

            reviews.append(
                review.model_dump(mode="json")
            )

            if review_id:
                seen_review_ids.add(review_id)

            if len(reviews) >= max_reviews:
                break

        return reviews
