from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.firebase import init_firebase
from app.api.routes import telemetry

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize Firebase on startup
    init_firebase()
    yield
    # Cleanup on shutdown (if needed)

app = FastAPI(
    title="Biofin Durian Backend",
    description="FastAPI backend for agricultural decision engine",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(telemetry.router)

@app.get("/health")
async def health_check():
    return {"status": "ok"}
