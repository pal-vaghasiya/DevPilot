from typing import List
from openai import OpenAI
from app.config import settings

client = OpenAI(api_key=settings.openai_api_key)


def generate_embeddings(texts: List[str], batch_size: int = 100) -> List[List[float]]:
    """
    Generate embeddings for a list of texts using OpenAI API.
    Processes in batches to respect API limits.

    Returns:
        List of embedding vectors.
    """
    all_embeddings = []

    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]

        response = client.embeddings.create(
            model=settings.embedding_model,
            input=batch,
        )

        batch_embeddings = [item.embedding for item in response.data]
        all_embeddings.extend(batch_embeddings)

    return all_embeddings


def generate_single_embedding(text: str) -> List[float]:
    """Generate embedding for a single text."""
    response = client.embeddings.create(
        model=settings.embedding_model,
        input=text,
    )
    return response.data[0].embedding
