"""
Read a folder of documents into chunks that remember their file and page.
"""

import hashlib
from dataclasses import dataclass
from pathlib import Path

from docx import Document
from pypdf import PdfReader

from docket.chunker import chunk_text

SUPPORTED = {
    ".pdf",
    ".docx",
    ".md",
}


@dataclass(frozen=True)
class Chunk:
    file: Path
    page: int
    text: str
    sha256: str


def read_pages(path: Path) -> list[tuple[int, str]]:
    """
    One (page_number, text) pair per page, numbered from 1.

    .pdf -> one pair per PDF page.
    .docx -> paragraphs joined, page 1.
    .md -> the whole file, page 1. Any other suffix -> ValueError
    """
    result: list[tuple[int, str]] = []
    if path.suffix == ".md":
        content = path.read_text(encoding="utf-8")
        result.append((1, content))
        return result
    if path.suffix == ".pdf":
        pages = PdfReader(path).pages
        for index, page in enumerate(pages, start=1):
            content = page.extract_text()
            result.append((index, content))
        return result
    if path.suffix == ".docx":
        paragraphs = Document(str(path)).paragraphs
        content = "\n".join(paragraph.text for paragraph in paragraphs)
        result.append((1, content))
        return result
    raise ValueError(f"File {path} is not supported")


def ingest_folder(folder: Path, size: int = 800, overlap: int = 200) -> list[Chunk]:
    """Every supported file in `folder`, sorted by name -> page -> chunks.
    Files with other suffixes are skipped. Blank chunks are dropped.
    """
    chunks: list[Chunk] = []
    for file in sorted(folder.iterdir()):
        if not file.is_file() or file.suffix not in SUPPORTED:
            continue
        sha256_value = hashlib.sha256(file.read_bytes()).hexdigest()
        page_contents = read_pages(file)
        if page_contents:
            for page_number, text in page_contents:
                values_chunked = chunk_text(text, size=size, overlap=overlap)
                for chunk in values_chunked:
                    if chunk.strip():
                        chunks.append(Chunk(file, page_number, chunk, sha256_value))
    return chunks
