"""
Write the three tiny files that tests/test_ingest.py reads. Run once, commit the output.
"""

from pathlib import Path

from docx import Document
from reportlab.pdfgen import canvas

HERE = Path(__file__).parent


def make_pdf() -> None:
    pdf = canvas.Canvas(str(HERE / "two_pages.pdf"), invariant=True)
    pdf.drawString(72, 720, "This is the first page of the Docket test PDF.")
    pdf.showPage()
    pdf.drawString(72, 720, "This is the second page of the Docket test PDF.")
    pdf.showPage()
    pdf.save()


def make_docx() -> None:
    document = Document()
    document.add_paragraph("This is the first paragraph of the letter.")
    document.add_paragraph("This is the second paragraph of the letter.")
    document.save(str(HERE / "letter.docx"))


def make_md() -> None:
    lines = ["# Docket notes", ""]
    for n in range(1, 31):
        lines.append(f"- Note {n}: every chunk keeps its file and its page.")
    (HERE / "notes.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    make_pdf()
    make_docx()
    make_md()
    print(sorted(path.name for path in HERE.iterdir()))
