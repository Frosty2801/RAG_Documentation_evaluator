from pathlib import Path
from typing import List

from bs4 import BeautifulSoup
from pypdf import PdfReader


def parse_document(path: str) -> List[dict]:
    """Extract text from PDF, Markdown, or HTML and return source segments."""
    # Resolve the path and determine the document file type.
    file_path = Path(path)
    suffix = file_path.suffix.lower()
    text = ""

    if suffix == ".pdf":
        # Extract text from each PDF page and join with blank lines.
        reader = PdfReader(str(file_path))
        pages = [page.extract_text() or "" for page in reader.pages]
        text = "\n\n".join(pages)
    elif suffix in {".md", ".markdown"}:
        # Read markdown content directly from the file.
        text = file_path.read_text(encoding="utf-8")
    elif suffix in {".html", ".htm"}:
        # Parse HTML, strip tags, and preserve line breaks.
        html = file_path.read_text(encoding="utf-8")
        soup = BeautifulSoup(html, "html.parser")
        text = soup.get_text(separator="\n")
    else:
        raise ValueError("Unsupported document type: %s" % suffix)

    if not text.strip():
        raise ValueError(f"No extractable text found in {path}")

    # Return a simple metadata object for the parsed document.
    return [{"source": file_path.name, "text": text}]
