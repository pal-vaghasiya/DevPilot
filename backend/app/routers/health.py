from fastapi import APIRouter
from app.schemas import HealthResponse
from app.services.vector_store import vector_store

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health_check():
    """Service health check endpoint."""
    # Check database
    db_status = "healthy"
    try:
        from app.database import engine
        with engine.connect() as conn:
            conn.exec_driver_sql("SELECT 1")
    except Exception:
        db_status = "unhealthy"

    # Check vector store
    vs_status = "healthy"
    try:
        total = vector_store.index.ntotal if vector_store.index else 0
        vs_status = f"healthy ({total} vectors)"
    except Exception:
        vs_status = "unhealthy"

    return HealthResponse(
        status="ok",
        database=db_status,
        vector_store=vs_status,
    )
