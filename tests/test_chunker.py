import itertools

import pytest

from docket.chunker import chunk_text


def test_chunks_overlap_by_configured_size() -> None:
    text = "a" * 1000 + "b" * 1000
    chunks = chunk_text(text, size=800, overlap=200)

    assert len(chunks) >= 2
    assert all(len(chunk) <= 800 for chunk in chunks)
    for left, right in itertools.pairwise(chunks):
        assert left[-200:] == right[:200]
    rebuilt = chunks[0] + "".join(chunk[200:] for chunk in chunks[1:])
    assert rebuilt == text


def test_short_text_is_one_chunk() -> None:
    assert chunk_text("hello", size=800, overlap=200) == ["hello"]


def test_overlap_must_be_smaller_then_size() -> None:
    with pytest.raises(ValueError):
        chunk_text("whatever", size=100, overlap=200)
