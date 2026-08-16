from typing import List, Tuple
from app.config import settings


def chunk_code(
    content: str,
    file_path: str,
    language: str,
    chunk_size: int = None,
    chunk_overlap: int = None,
) -> List[dict]:
    """
    Split a code file into overlapping chunks.

    Each chunk includes file path context as a header so the LLM
    knows which file and lines the code comes from.

    Returns:
        List of dicts with keys: content, start_line, end_line, file_path, language
    """
    if chunk_size is None:
        chunk_size = settings.chunk_size
    if chunk_overlap is None:
        chunk_overlap = settings.chunk_overlap

    lines = content.split("\n")
    chunks = []

    # Small files get a single chunk
    if len(lines) <= chunk_size:
        chunk_text = _build_chunk_text(file_path, 1, len(lines), content)
        chunks.append({
            "content": chunk_text,
            "start_line": 1,
            "end_line": len(lines),
            "file_path": file_path,
            "language": language,
        })
        return chunks

    # Sliding window chunking
    start = 0
    while start < len(lines):
        end = min(start + chunk_size, len(lines))
        chunk_lines = lines[start:end]
        chunk_content = "\n".join(chunk_lines)

        chunk_text = _build_chunk_text(file_path, start + 1, end, chunk_content)

        chunks.append({
            "content": chunk_text,
            "start_line": start + 1,
            "end_line": end,
            "file_path": file_path,
            "language": language,
        })

        # Move forward, but stop if we've reached the end
        if end >= len(lines):
            break
        start += chunk_size - chunk_overlap

    return chunks


def _build_chunk_text(file_path: str, start_line: int, end_line: int, content: str) -> str:
    """Build chunk text with file context header."""
    return f"# File: {file_path} (lines {start_line}-{end_line})\n\n{content}"
