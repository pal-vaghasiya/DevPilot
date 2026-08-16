import os
import json
import faiss
import numpy as np
from typing import List, Dict, Optional, Tuple
from app.config import settings


class VectorStore:
    """FAISS-based vector store for code chunk embeddings."""

    def __init__(self):
        self.dimension = settings.embedding_dimension
        self.index: Optional[faiss.IndexFlatL2] = None
        self.metadata: Dict[int, dict] = {}  # FAISS ID -> chunk metadata
        self.next_id = 0
        self.id_map: Dict[int, int] = {}  # sequential position -> chunk DB ID
        self._init_index()

    def _init_index(self):
        """Initialize an empty FAISS index."""
        self.index = faiss.IndexFlatL2(self.dimension)

    def add_embeddings(
        self,
        embeddings: List[List[float]],
        metadata_list: List[dict],
    ):
        """
        Add embeddings with metadata to the index.

        metadata_list items should have: repo_id, chunk_id, file_path, start_line, end_line, content, language
        """
        if not embeddings:
            return

        vectors = np.array(embeddings, dtype=np.float32)
        start_id = self.next_id

        self.index.add(vectors)

        for i, meta in enumerate(metadata_list):
            idx = start_id + i
            self.metadata[idx] = meta
            self.next_id = idx + 1

    def search(
        self,
        query_embedding: List[float],
        repo_id: int,
        top_k: int = 8,
    ) -> List[dict]:
        """
        Search for similar chunks, filtered by repo_id.

        Returns list of metadata dicts with added 'score' field.
        """
        if self.index is None or self.index.ntotal == 0:
            return []

        # Search more than top_k to account for repo filtering
        search_k = min(top_k * 5, self.index.ntotal)
        query_vec = np.array([query_embedding], dtype=np.float32)

        distances, indices = self.index.search(query_vec, search_k)

        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx == -1:
                continue
            meta = self.metadata.get(int(idx))
            if meta and meta.get("repo_id") == repo_id:
                result = {**meta, "score": float(dist)}
                results.append(result)
                if len(results) >= top_k:
                    break

        return results

    def delete_by_repo(self, repo_id: int):
        """
        Delete all embeddings for a repository.
        Since FAISS doesn't support deletion well, we rebuild the index.
        """
        # Collect all vectors and metadata that don't belong to this repo
        remaining_meta = {}
        remaining_vectors = []

        for idx in range(self.next_id):
            meta = self.metadata.get(idx)
            if meta and meta.get("repo_id") != repo_id:
                new_idx = len(remaining_vectors)
                remaining_meta[new_idx] = meta
                # We need to reconstruct the vector from the index
                if idx < self.index.ntotal:
                    vec = self.index.reconstruct(int(idx))
                    remaining_vectors.append(vec)

        # Rebuild index
        self._init_index()
        self.metadata = {}
        self.next_id = 0

        if remaining_vectors:
            vectors = np.array(remaining_vectors, dtype=np.float32)
            self.index.add(vectors)
            self.metadata = remaining_meta
            self.next_id = len(remaining_vectors)

    def save(self):
        """Save FAISS index and metadata to disk."""
        os.makedirs(settings.faiss_index_path, exist_ok=True)

        index_path = os.path.join(settings.faiss_index_path, "index.faiss")
        meta_path = os.path.join(settings.faiss_index_path, "metadata.json")

        if self.index is not None and self.index.ntotal > 0:
            faiss.write_index(self.index, index_path)

        with open(meta_path, "w") as f:
            # Convert int keys to strings for JSON
            serializable = {str(k): v for k, v in self.metadata.items()}
            json.dump({"metadata": serializable, "next_id": self.next_id}, f)

    def load(self):
        """Load FAISS index and metadata from disk."""
        index_path = os.path.join(settings.faiss_index_path, "index.faiss")
        meta_path = os.path.join(settings.faiss_index_path, "metadata.json")

        if os.path.exists(index_path):
            self.index = faiss.read_index(index_path)
        else:
            self._init_index()

        if os.path.exists(meta_path):
            with open(meta_path, "r") as f:
                data = json.load(f)
                self.metadata = {int(k): v for k, v in data["metadata"].items()}
                self.next_id = data.get("next_id", 0)
        else:
            self.metadata = {}
            self.next_id = 0


# Singleton instance
vector_store = VectorStore()
