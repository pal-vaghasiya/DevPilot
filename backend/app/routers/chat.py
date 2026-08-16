from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Repository, RepoStatus
from app.schemas import ChatRequest, ChatResponse
from app.services.rag_service import query

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Send a question about a repository and get a RAG-powered answer.
    """
    # Verify repo exists and is ready
    repo = db.query(Repository).filter(Repository.id == request.repo_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")

    if repo.status != RepoStatus.READY:
        raise HTTPException(
            status_code=400,
            detail=f"Repository is not ready. Current status: {repo.status}",
        )

    # Run RAG pipeline
    try:
        response = query(
            question=request.question,
            repo_id=request.repo_id,
            mode=request.mode,
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")
