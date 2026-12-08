import hashlib
from pathlib import Path

import pytest

from docket.ingest import Chunk, ingest_folder, read_pages

FIXTURES = Path(__file__).parent / "fixtures"


def test_read_pages_markdown_is_one_page() -> None:
    pages = read_pages(FIXTURES / "notes.md")
    assert [number for number, _ in pages] == [1]
    assert pages[0][1].startswith("# Docket notes")


def test_read_pages_pdf_numbers_pages_from_one() -> None:
    pages = read_pages(FIXTURES / "two_pages.pdf")
    assert [number for number, _ in pages] == [1, 2]
    assert "first page" in pages[0][1]
    assert "second page" in pages[1][1]


def test_read_pages_docx_joins_paragraphs_into_page_one() -> None:
    pages = read_pages(FIXTURES / "letter.docx")
    assert [number for number, _ in pages] == [1]
    assert "first paragraph" in pages[0][1]
    assert "second paragraph" in pages[0][1]


def test_read_pages_rejects_unsupported_suffix() -> None:
    with pytest.raises(ValueError):
        read_pages(FIXTURES / "make_fixtures.py")


def test_ingest_folder_yields_chunks_with_file_and_page() -> None:
    fixtures = Path(__file__).parent / "fixtures"
    chunks = ingest_folder(fixtures, size=800, overlap=200)
    assert {c.file.name for c in chunks} == {"two_pages.pdf", "letter.docx", "notes.md"}
    assert {c.page for c in chunks if c.file.suffix == ".pdf"} == {1, 2}
    assert all(c.text.strip() for c in chunks)
    assert len({c.sha256 for c in chunks if c.file.name == "notes.md"}) == 1


def test_ingest_folder_sha256_is_the_hash_of_the_file_bytes() -> None:
    chunks = ingest_folder(FIXTURES)
    notes = [c for c in chunks if c.file.name == "notes.md"]
    assert len(notes) > 1
    assert all(isinstance(c, Chunk) for c in chunks)
    expected = hashlib.sha256((FIXTURES / "notes.md").read_bytes()).hexdigest()
    assert {c.sha256 for c in notes} == {expected}
