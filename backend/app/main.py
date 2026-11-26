"""
FareWise AI - FastAPI Application Server
Multi-platform ride fare comparison and ML surge forecasting engine.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.services.ml_engine import get_model
from app.routes.fares import router as fares_router
from app.routes.chat import router as chat_router
from app.routes.locations import router as locations_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup actions
    print(f"Starting {settings.PROJECT_NAME} v{settings.VERSION}...")
    init_db()
    # Preload ML model into memory
    get_model()
    yield
    # Shutdown actions
    print("Shutting down FareWise AI...")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Intelligent ride-fare comparison & surge-forecasting chatbot for Indian commuters (Rapido, Uber, Ola).",
    lifespan=lifespan
)

# CORS configuration for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers under /api
app.include_router(fares_router, prefix=settings.API_PREFIX)
app.include_router(chat_router, prefix=settings.API_PREFIX)
app.include_router(locations_router, prefix=settings.API_PREFIX)


@app.get("/api/health")
async def health_check():
    """Health and status check."""
    return {
        "status": "healthy",
        "app": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "llm_configured": bool(settings.GEMINI_API_KEY or settings.OPENAI_API_KEY),
        "llm_provider": "gemini" if settings.GEMINI_API_KEY else ("openai" if settings.OPENAI_API_KEY else "local-heuristic")
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
