
from app.agents.product_understanding import understand_product


def main():

    print("=" * 50)
    print("     PRODUCT UNDERSTANDING AGENT")
    print("=" * 50)

    user_input = input("\nWhat are you looking for? ")

    try:
        result = understand_product(user_input)

        print("\n========== EXTRACTED PRODUCT DATA ==========\n")

        print(result.model_dump_json(indent=4))

    except Exception as e:
        print(f"\nError: {e}")


if __name__ == "__main__":
    main()
