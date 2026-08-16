from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.database import init_db
from app.routers import health, repos, chat
from app.services.vector_store import vector_store


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database and vector store on startup."""
    init_db()
    vector_store.load()
    yield


app = FastAPI(
    title="DevPilot",
    description="RAG-Based AI Software Engineering Assistant",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(repos.router, prefix="/api", tags=["Repositories"])
app.include_router(chat.router, prefix="/api", tags=["Chat"])
