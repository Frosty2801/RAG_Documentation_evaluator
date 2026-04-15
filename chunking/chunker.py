import re
from typing import List


def split_by_headers(text: str) -> List[str]:
    # Use markdown headers as natural section boundaries.
    header_pattern = re.compile(r"(?m)^#{1,6}\s+.*$")
    matches = list(header_pattern.finditer(text))
    if not matches:
        return [text.strip()] if text.strip() else []

    blocks = []
    for index, match in enumerate(matches):
        start = match.start()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        block = text[start:end].strip()
        if block:
            blocks.append(block)
    return blocks


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 150) -> List[str]:
    """Chunk text using a size- and header-aware strategy."""
    # First break the document into header-based blocks.
    blocks = split_by_headers(text)
    chunks = []

    for block in blocks:
        start = 0
        # Create overlapping chunks to preserve context across boundaries.
        while start < len(block):
            end = min(start + chunk_size, len(block))
            chunks.append(block[start:end].strip())
            start += chunk_size - overlap

    # Filter out very small fragments that are unlikely to be useful.
    return [chunk for chunk in chunks if len(chunk) > 50]
