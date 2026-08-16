import traceback
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Repository, CodeChunk, RepoStatus
from app.schemas import RepoCreate, RepoResponse
from app.services.github_service import clone_repo, delete_repo_files
from app.services.parser_service import parse_repository
from app.services.chunker_service import chunk_code
from app.services.embedding_service import generate_embeddings
from app.services.vector_store import vector_store

router = APIRouter()


def _ingest_repo(repo_id: int, url: str):
    """
    Background task: clone, parse, chunk, embed, and index a repository.
    """
    from app.database import SessionLocal
    db = SessionLocal()

    try:
        repo = db.query(Repository).filter(Repository.id == repo_id).first()
        if not repo:
            return

        # Step 1: Clone
        repo.status = RepoStatus.CLONING
        db.commit()

        clone_path = clone_repo(url)

        # Step 2: Parse
        repo.status = RepoStatus.PARSING
        db.commit()

        files = parse_repository(clone_path)
        repo.file_count = len(files)
        db.commit()

        # Step 3: Chunk all files
        all_chunks = []
        for file_path, content, language in files:
            chunks = chunk_code(content, file_path, language)
            all_chunks.extend(chunks)

        # Step 4: Save chunks to database
        db_chunks = []
        for chunk in all_chunks:
            db_chunk = CodeChunk(
                repo_id=repo_id,
                file_path=chunk["file_path"],
                content=chunk["content"],
                start_line=chunk["start_line"],
                end_line=chunk["end_line"],
                language=chunk["language"],
            )
            db.add(db_chunk)
            db_chunks.append(db_chunk)

        db.commit()

        # Refresh to get IDs
        for c in db_chunks:
            db.refresh(c)

        repo.chunk_count = len(db_chunks)
        db.commit()

        # Step 5: Generate embeddings
        repo.status = RepoStatus.EMBEDDING
        db.commit()

        chunk_texts = [c["content"] for c in all_chunks]
        embeddings = generate_embeddings(chunk_texts)

        # Step 6: Add to vector store
        metadata_list = [
            {
                "repo_id": repo_id,
                "chunk_id": db_chunks[i].id,
                "file_path": all_chunks[i]["file_path"],
                "start_line": all_chunks[i]["start_line"],
                "end_line": all_chunks[i]["end_line"],
                "content": all_chunks[i]["content"],
                "language": all_chunks[i]["language"],
            }
            for i in range(len(all_chunks))
        ]

        vector_store.add_embeddings(embeddings, metadata_list)
        vector_store.save()

        # Done
        repo.status = RepoStatus.READY
        db.commit()

    except Exception as e:
        repo = db.query(Repository).filter(Repository.id == repo_id).first()
        if repo:
            repo.status = RepoStatus.ERROR
            repo.error_message = str(e)[:500]
            db.commit()
        traceback.print_exc()
    finally:
        db.close()


@router.post("/repos", response_model=RepoResponse)
def add_repository(
    repo_data: RepoCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """Add a GitHub repository for ingestion."""
    # Check if repo already exists
    existing = db.query(Repository).filter(Repository.url == repo_data.url).first()
    if existing:
        raise HTTPException(status_code=400, detail="Repository already added")

    # Extract name from URL
    name = repo_data.url.rstrip("/").split("/")[-1].replace(".git", "")

    repo = Repository(
        name=name,
        url=repo_data.url,
        status=RepoStatus.PENDING,
    )
    db.add(repo)
    db.commit()
    db.refresh(repo)

    # Start background ingestion
    background_tasks.add_task(_ingest_repo, repo.id, repo_data.url)

    return repo


@router.get("/repos", response_model=List[RepoResponse])
def list_repositories(db: Session = Depends(get_db)):
    """List all repositories."""
    repos = db.query(Repository).order_by(Repository.created_at.desc()).all()
    return repos


@router.get("/repos/{repo_id}", response_model=RepoResponse)
def get_repository(repo_id: int, db: Session = Depends(get_db)):
    """Get a single repository by ID."""
    repo = db.query(Repository).filter(Repository.id == repo_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")
    return repo


@router.delete("/repos/{repo_id}")
def delete_repository(repo_id: int, db: Session = Depends(get_db)):
    """Delete a repository and its data."""
    repo = db.query(Repository).filter(Repository.id == repo_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")

    # Remove from vector store
    vector_store.delete_by_repo(repo_id)
    vector_store.save()

    # Delete cloned files
    delete_repo_files(repo.name)

    # Delete from database (cascades to chunks)
    db.delete(repo)
    db.commit()

    return {"message": "Repository deleted successfully"}
