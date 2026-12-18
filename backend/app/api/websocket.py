
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.services.product_collection import (
    collect_product_information_from_frontend
)

from app.services.shopping_workflow import search_and_match


router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):

    await websocket.accept()

    await websocket.send_json({
        "type": "connection",
        "status": "connected",
        "message": "Connected to Shopping Buddy"
    })

    try:

        # =====================================
        # 1. COLLECT PRODUCT REQUIREMENTS
        # =====================================

        product_data = await collect_product_information_from_frontend(
            websocket
        )

        if product_data is None:
            return

        # =====================================
        # 2. START PRODUCT SEARCH WORKFLOW
        # =====================================

        await websocket.send_json({
            "type": "status",
            "message": "Product requirements collected. Starting product search..."
        })

        # =====================================
        # 3. WEBSOCKET PROGRESS CALLBACK
        # =====================================

        async def send_progress(event):

            await websocket.send_json(event)

        # =====================================
        # 4. SEARCH AND MATCH PRODUCTS
        # =====================================

        result = await search_and_match(
            product_data,
            progress_callback=send_progress
        )

        # =====================================
        # 5. WORKFLOW COMPLETED
        # =====================================

        await websocket.send_json({
            "type": "shopping_completed",
            "status": result["status"],
            "message": "Shopping research completed successfully."
        })

    except WebSocketDisconnect:

        print("Shopping Buddy frontend disconnected.")

    except Exception as error:

        print(f"Shopping Buddy WebSocket error: {error}")

        try:
            await websocket.send_json({
                "type": "error",
                "message": str(error)
            })
        except Exception:
            pass
