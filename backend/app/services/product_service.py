# app\services\product_service.py
import json
from pathlib import Path

from app.agents.product_understanding import understand_product


BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = BASE_DIR / "input" / "product_request.json"
OUTPUT_FILE = BASE_DIR / "output" / "product_metadata.json"


def read_product_request() -> str:

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return data["user_request"]


def save_product_metadata(product_data):

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            product_data.model_dump(mode="json"),
            file,
            indent=4,
            ensure_ascii=False
        )


def process_product_request():

    user_input = read_product_request()

    product_data = understand_product(user_input)

    save_product_metadata(product_data)

    print("\nProduct metadata saved successfully!")
    print(f"Output: {OUTPUT_FILE}")
