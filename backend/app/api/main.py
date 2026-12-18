
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.websocket import router as websocket_router


app = FastAPI(
    title="Shopping Buddy API",
    description="API for Shopping Buddy desktop application",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register WebSocket routes
app.include_router(websocket_router)


@app.get("/")
async def root():
    return {
        "application": "Shopping Buddy",
        "status": "running",
        "message": "Shopping Buddy API is ready"
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy"
    }
