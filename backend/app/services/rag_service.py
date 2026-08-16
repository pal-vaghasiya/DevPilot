from typing import List
from app.config import settings
from app.services.embedding_service import generate_single_embedding
from app.services.vector_store import vector_store
from app.services.llm_service import chat_completion
from app.schemas import ChatResponse, SourceChunk


def query(question: str, repo_id: int, mode: str = "general") -> ChatResponse:
    """
    Full RAG pipeline:
    1. Embed the question
    2. Search vector store for relevant chunks
    3. Build prompt with context
    4. Get LLM response
    5. Return answer with sources
    """
    # Step 1: Embed the question
    query_embedding = generate_single_embedding(question)

    # Step 2: Retrieve relevant chunks
    results = vector_store.search(
        query_embedding=query_embedding,
        repo_id=repo_id,
        top_k=settings.top_k,
    )

    if not results:
        return ChatResponse(
            answer="I couldn't find any relevant code in this repository to answer your question. "
                   "Please make sure the repository has been fully ingested.",
            sources=[],
            model=settings.llm_model,
        )

    # Step 3 & 4: Generate answer with context
    answer = chat_completion(
        question=question,
        context_chunks=results,
        mode=mode,
    )

    # Step 5: Build source references
    sources = [
        SourceChunk(
            file_path=r["file_path"],
            start_line=r["start_line"],
            end_line=r["end_line"],
            content=r.get("content", "")[:500],  # Truncate for response
            language=r.get("language"),
        )
        for r in results
    ]

    return ChatResponse(
        answer=answer,
        sources=sources,
        model=settings.llm_model,
    )
