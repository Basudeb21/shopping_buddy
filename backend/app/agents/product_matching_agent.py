
import re
from decimal import Decimal

from app.schema.product import ProductMetaData
from app.schema.product_listing import ProductListing


class ProductMatchingAgent:

    WEIGHTS = {
        "product_identity": 30,
        "budget": 20,
        "brand": 10,
        "ram": 15,
        "storage": 15,
        "color": 10
    }

    VARIANT_WORDS = {
        "pro", "plus", "ultra", "lite", "neo", "fe", "max"
    }

    def match_product(
        self,
        requirements: ProductMetaData,
        product: ProductListing
    ) -> dict:

        specifications = product.attributes.get("specifications", [])

        if not isinstance(specifications, list):
            specifications = []

        specs_text = " ".join(str(item) for item in specifications)

        checks = {}

        # 1. Product identity
        checks["product_identity"] = self.check_product_identity(
            requirements.name,
            product.title
        )

        # 2. Budget
        checks["budget"] = self.check_budget(
            requirements,
            product.price
        )

        # 3. Brand
        checks["brand"] = self.check_brand(
            requirements,
            product.title
        )

        # 4. RAM
        requested_ram = requirements.additional_data.get("ram")

        if requested_ram is not None:
            actual_ram = self.extract_ram(specs_text)

            checks["ram"] = self.compare_specification(
                requested_ram,
                actual_ram
            )

        # 5. Storage
        requested_storage = requirements.additional_data.get("storage")

        if requested_storage is not None:
            actual_storage = self.extract_storage(specs_text)

            checks["storage"] = self.compare_specification(
                requested_storage,
                actual_storage
            )

        # 6. Color
        requested_colors = requirements.color.copy()

        additional_color = requirements.additional_data.get("color")

        if isinstance(additional_color, str):
            requested_colors.append(additional_color)

        if requested_colors:
            checks["color"] = self.check_color(
                requested_colors,
                product.title
            )

        # 7. Other requirements that cannot currently be verified
        known_fields = {
            "ram",
            "storage",
            "color"
        }

        for field_name, requested_value in requirements.additional_data.items():

            if field_name in known_fields:
                continue

            checks[field_name] = {
                "status": "unknown",
                "requested": requested_value,
                "actual": None,
                "explanation": "This requirement is not currently verifiable from the listing."
            }

        # 8. Calculate weighted score
        score, confidence = self.calculate_score(checks)

        # 9. Determine classification
        identity_status = checks["product_identity"]["status"]

        if identity_status == "matched" and score >= 85 and confidence >= 70:
            status = "strong_match"

        elif score >= 50:
            status = "alternative"

        else:
            status = "unverified"

        return {
            "product_id": product.product_id,
            "title": product.title,
            "status": status,
            "match_score": score,
            "confidence": confidence,
            "checks": checks
        }

    @staticmethod
    def is_generic_category(name):

        categories = {
            "smartphone", "smartphones",
            "mobile", "mobiles",
            "laptop", "laptops",
            "headphones", "earphones",
            "smartwatch", "watch",
            "shoes", "books", "novels",
            "tablet", "tablets"
        }

        return name.lower().strip() in categories

    def check_product_identity(self, requested_name, product_title):
        if self.is_generic_category(requested_name):
            return self.result(
                "matched",
                requested_name,
                product_title,
                "Product category was used as the search identity."
            )

        requested = self.normalize(requested_name)
        title = self.normalize(product_title)

        if not requested or not title:
            return self.result(
                "unknown", requested_name, product_title,
                "Product identity could not be verified."
            )

        if requested in title:
            remaining = title.split(requested, 1)[1].strip().split()

            if remaining and remaining[0] in self.VARIANT_WORDS:
                return self.result(
                    "different_variant",
                    requested_name,
                    product_title,
                    "This is a different variant of the requested model."
                )

            return self.result(
                "matched",
                requested_name,
                product_title,
                "Requested product identity found in the listing."
            )

        requested_tokens = set(requested.split())
        title_tokens = set(title.split())

        overlap = requested_tokens.intersection(title_tokens)

        if overlap:
            return self.result(
                "related",
                requested_name,
                product_title,
                "The listing shares some product identity terms."
            )

        return self.result(
            "unknown",
            requested_name,
            product_title,
            "Exact product identity could not be established."
        )

    def check_budget(self, requirements, price):

        price = Decimal(str(price))

        if requirements.min_price is not None:
            minimum = Decimal(str(requirements.min_price))

            if price < minimum:
                return self.result(
                    "not_matched",
                    str(minimum),
                    str(price),
                    "Product price is below the specified minimum."
                )

        if requirements.max_price is not None:
            maximum = Decimal(str(requirements.max_price))

            if price > maximum:
                return self.result(
                    "not_matched",
                    str(maximum),
                    str(price),
                    "Product price exceeds the specified maximum."
                )

        if (
            requirements.min_price is None
            and requirements.max_price is None
        ):
            return self.result(
                "unknown", None, str(price),
                "No budget was specified."
            )

        return self.result(
            "matched",
            {
                "min": requirements.min_price,
                "max": requirements.max_price
            },
            str(price),
            "Product price is within the specified range."
        )

    def check_brand(self, requirements, title):

        if not requirements.preferred_brands:
            return self.result(
                "unknown", None, title,
                "No preferred brand was specified."
            )

        title = self.normalize(title)

        for brand in requirements.preferred_brands:
            if self.normalize(brand) in title:
                return self.result(
                    "matched",
                    requirements.preferred_brands,
                    brand,
                    "Preferred brand found in product title."
                )

        return self.result(
            "not_matched",
            requirements.preferred_brands,
            title,
            "Preferred brand was not found in product title."
        )

    def extract_ram(self, specifications):

        match = re.search(
            r"(\d+)\s*GB\s*RAM",
            specifications,
            re.IGNORECASE
        )

        return int(match.group(1)) if match else None

    def extract_storage(self, specifications):

        match = re.search(
            r"(\d+)\s*GB\s*(?:ROM|Internal\s+Storage|Storage)",
            specifications,
            re.IGNORECASE
        )

        return int(match.group(1)) if match else None

    def compare_specification(self, requested, actual):

        if actual is None:
            return self.result(
                "unknown",
                requested,
                None,
                "Specification was not found in the product listing."
            )

        try:
            requested_value = int(requested)
            actual_value = int(actual)
        except (ValueError, TypeError):
            return self.result(
                "unknown", requested, actual,
                "Specification could not be compared."
            )

        status = (
            "matched"
            if requested_value == actual_value
            else "not_matched"
        )

        return self.result(
            status,
            requested_value,
            actual_value,
            "Specification matches." if status == "matched"
            else "Specification differs from the requested value."
        )

    def check_color(self, requested_colors, title):

        title = self.normalize(title)

        matched_color = next(
            (
                color for color in requested_colors
                if self.normalize(color) in title
            ),
            None
        )

        if matched_color:
            return self.result(
                "matched",
                requested_colors,
                matched_color,
                "Requested color found in product title."
            )

        return self.result(
            "not_matched",
            requested_colors,
            title,
            "Requested color was not found in product title."
        )

    def calculate_score(self, checks):

        total_weight = 0
        earned_score = 0
        known_weight = 0

        for field, result in checks.items():

            weight = self.WEIGHTS.get(field, 0)

            if weight == 0:
                continue

            total_weight += weight

            status = result["status"]

            if status == "unknown":
                continue

            known_weight += weight

            if status == "matched":
                earned_score += weight

            elif status in {"related", "different_variant"}:
                earned_score += weight * 0.5

        if total_weight == 0:
            return 0, 0

        score = round((earned_score / total_weight) * 100)

        confidence = round((known_weight / total_weight) * 100)

        return score, confidence

    @staticmethod
    def normalize(value):

        value = str(value).lower()
        value = re.sub(r"[^a-z0-9]+", " ", value)

        return " ".join(value.split())

    @staticmethod
    def result(status, requested, actual, explanation):

        return {
            "status": status,
            "requested": requested,
            "actual": actual,
            "explanation": explanation
        }

    def match_products(self, requirements, products):

        return [
            self.match_product(requirements, product)
            for product in products
        ]
