"""Cut text into overlapping chunks of bounded length."""


def chunk_text(text: str, size: int = 800, overlap: int = 200) -> list[str]:
    """Chunks of at most `size` characters; neighbours share `overlap` characters.

    Start at 0, move by `size - overlap`, stop at the chunk whose end reaches
    len(text). "" → []. overlap >= size → ValueError.
    """
    if overlap >= size:
        raise ValueError("Overlap must be smaller than size.")
    if len(text) == 0:
        return []

    chunks: list[str] = []
    start: int = 0
    while True:
        chunks.append(text[start : start + size])
        if start + size >= len(text):
            break
        start += size - overlap
    return chunks
