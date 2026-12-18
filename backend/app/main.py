
from app.services.product_collection import collect_product_information
from app.services.shopping_workflow import run_shopping_workflow


def main():

    # Step 1: Collect user requirements
    product_data = collect_product_information()

    if product_data is None:
        print("Product requirement collection failed.")
        return

    # Step 2: Search, match and save products
    run_shopping_workflow(product_data)


if __name__ == "__main__":
    main()
