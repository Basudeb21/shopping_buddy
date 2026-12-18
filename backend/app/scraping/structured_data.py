
import json

from typing import Any
from bs4 import BeautifulSoup


def extract_json_ld(html: str) -> list[dict[str, Any]]:
    """
    Extract JSON-LD structured data from HTML.

    Returns:
        A list of dictionaries containing structured data.
    """
    soup = BeautifulSoup(html, "lxml")
    scripts = soup.select('script[type="application/ld+json"]')

    extracted_data = []

    for script in scripts:
        raw_json = script.string or script.get_text(strip=True)

        if not raw_json:
            continue

        try:
            data = json.loads(raw_json)
        except json.JSONDecodeError:
            continue

        if isinstance(data, list):
            extracted_data.extend(
                item for item in data if isinstance(item, dict)
            )

        elif isinstance(data, dict):
            graph = data.get("@graph")

            if isinstance(graph, list):
                extracted_data.extend(
                    item for item in graph if isinstance(item, dict)
                )
            else:
                extracted_data.append(data)

    return extracted_data
