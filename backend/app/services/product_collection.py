
import json
from pathlib import Path
import asyncio
from app.agents.requirement_planner import create_requirement_plan

from app.agents.product_understanding import (
    generate_question,
    understand_product
)


BASE_DIR = Path(__file__).resolve().parents[2]
OUTPUT_FILE = BASE_DIR / "output" / "product_metadata.json"

SKIP_ANSWERS = {
    "skip",
    "none",
    "n/a",
    "no",
    "no preference",
    "not applicable"
}


def collect_product_information():

    print("\n========================================")
    print("       PRODUCT REQUIREMENT AGENT")
    print("========================================")

    # Step 1: Get the initial shopping request
    user_request = input(
        "\nAgent: What are you looking to buy today?\nYou: "
    ).strip()

    if not user_request:
        print("Please enter a shopping request.")
        return None

    # Step 2: Create the requirement plan
    print("\nAnalyzing your shopping requirements...")

    plan = create_requirement_plan(user_request)

    product_name = plan.product_name
    category = plan.category

    print("\n========================================")
    print("       REQUIREMENT PLAN")
    print("========================================")

    print(f"Product: {product_name}")
    print(f"Category: {category}")
    print(f"Questions planned: {len(plan.requirements)}")

    for index, requirement in enumerate(plan.requirements, start=1):
        status = "Required" if requirement.required else "Optional"

        print(
            f"{index}. {requirement.field_name} "
            f"({status})"
        )

    # Step 3: Collect only relevant requirements
    conversation = [
        f"Initial user request: {user_request}",
        f"Planned product name: {product_name}",
        f"Planned category: {category}"
    ]

    collected_answers = []

    for requirement in plan.requirements:

        previous_answers = "\n".join(collected_answers)

        question_text = generate_question(
            field_name=requirement.field_name,
            description=requirement.description,
            required=requirement.required,
            product_name=product_name,
            category=category,
            question_guidance=requirement.question_guidance,
            previous_answers=previous_answers
        )

        print(f"\nAgent: {question_text}")

        while True:

            answer = input("You: ").strip()

            if not answer:
                print("Please provide an answer.")
                continue

            if answer.lower() in SKIP_ANSWERS:

                if requirement.required:
                    print(
                        "This information is important. "
                        "Please provide an answer."
                    )
                    continue

                answer = "Not provided"
                break

            break

        collected_answers.append(
            f"{requirement.field_name}: {answer}"
        )

        conversation.append(
            f"Field: {requirement.field_name}\n"
            f"Description: {requirement.description}\n"
            f"Question: {question_text}\n"
            f"User Answer: {answer}"
        )

    # Step 4: Extract structured product information
    print("\nProcessing your requirements...")

    conversation_text = "\n\n".join(conversation)

    product_data = understand_product(conversation_text)

    # Step 5: Save JSON
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:

        json.dump(
            product_data.model_dump(mode="json"),
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n========================================")
    print("Product information collected!")
    print(f"Saved to: {OUTPUT_FILE}")
    print("========================================")

    print("\nGenerated Product Metadata:\n")
    print(product_data.model_dump_json(indent=4))

    return product_data

async def collect_product_information_from_frontend(websocket):

    # Step 1: Receive initial shopping request
    request_data = await websocket.receive_json()

    if request_data.get("type") != "start_shopping":
        raise ValueError("Invalid shopping request.")

    user_request = request_data.get("message", "").strip()

    if not user_request:
        await websocket.send_json({
            "type": "error",
            "message": "Please enter a shopping request."
        })
        return None

    await websocket.send_json({
        "type": "status",
        "message": "Analyzing your shopping requirements..."
    })

    # Step 2: Generate requirement plan
    plan = await asyncio.to_thread(
        create_requirement_plan,
        user_request
    )

    product_name = plan.product_name
    category = plan.category

    await websocket.send_json({
        "type": "requirement_plan",
        "product_name": product_name,
        "category": category,
        "total_questions": len(plan.requirements),
        "requirements": [
            requirement.model_dump(mode="json")
            for requirement in plan.requirements
        ]
    })

    # Step 3: Collect answers through WebSocket
    conversation = [
        f"Initial user request: {user_request}",
        f"Planned product name: {product_name}",
        f"Planned category: {category}"
    ]

    collected_answers = []

    for index, requirement in enumerate(plan.requirements, start=1):

        previous_answers = "\n".join(collected_answers)

        question_text = await asyncio.to_thread(
            generate_question,
            field_name=requirement.field_name,
            description=requirement.description,
            required=requirement.required,
            product_name=product_name,
            category=category,
            question_guidance=requirement.question_guidance,
            previous_answers=previous_answers
        )

        await websocket.send_json({
            "type": "question",
            "index": index,
            "total": len(plan.requirements),
            "field_name": requirement.field_name,
            "required": requirement.required,
            "question": question_text
        })

        while True:

            answer_data = await websocket.receive_json()

            if answer_data.get("type") != "answer":
                await websocket.send_json({
                    "type": "error",
                    "message": "Expected an answer."
                })
                continue

            answer = answer_data.get("message", "").strip()

            if not answer:
                await websocket.send_json({
                    "type": "validation_error",
                    "message": "Please provide an answer."
                })
                continue

            if answer.lower() in SKIP_ANSWERS:

                if requirement.required:
                    await websocket.send_json({
                        "type": "validation_error",
                        "message": "This information is important. Please provide an answer."
                    })
                    continue

                answer = "Not provided"

            break

        collected_answers.append(
            f"{requirement.field_name}: {answer}"
        )

        conversation.append(
            f"Field: {requirement.field_name}\n"
            f"Description: {requirement.description}\n"
            f"Question: {question_text}\n"
            f"User Answer: {answer}"
        )

    # Step 4: Generate structured product metadata
    await websocket.send_json({
        "type": "status",
        "message": "Processing your requirements..."
    })

    conversation_text = "\n\n".join(conversation)

    product_data = await asyncio.to_thread(
        understand_product,
        conversation_text
    )

    # Step 5: Save JSON
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            product_data.model_dump(mode="json"),
            file,
            indent=4,
            ensure_ascii=False
        )

    # Step 6: Send metadata to frontend
    await websocket.send_json({
        "type": "metadata_ready",
        "message": "Product information collected successfully.",
        "product_data": product_data.model_dump(mode="json")
    })

    return product_data
