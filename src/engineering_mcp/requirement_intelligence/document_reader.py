"""Read requirement documents from DOCX, PDF, Markdown, and plain text."""

from __future__ import annotations

from pathlib import Path

from engineering_mcp.domain.errors import RequirementParseError
from engineering_mcp.requirement_intelligence.models import RequirementDocument


class RequirementDocumentReader:
    def read(self, path: Path) -> RequirementDocument:
        suffix = path.suffix.lower()
        if suffix in {".md", ".txt"}:
            return RequirementDocument(path=path.as_posix(), text=path.read_text(encoding="utf-8"))
        if suffix == ".docx":
            return self._read_docx(path)
        if suffix == ".pdf":
            return self._read_pdf(path)
        raise RequirementParseError(f"Unsupported requirement document type: {path.suffix}")

    def _read_docx(self, path: Path) -> RequirementDocument:
        try:
            from docx import Document
        except ImportError as exc:
            raise RequirementParseError("python-docx is not installed.") from exc
        document = Document(str(path))
        text = "\n".join(paragraph.text for paragraph in document.paragraphs if paragraph.text.strip())
        return RequirementDocument(path=path.as_posix(), text=text)

    def _read_pdf(self, path: Path) -> RequirementDocument:
        try:
            import fitz
        except ImportError as exc:
            raise RequirementParseError("PyMuPDF is not installed.") from exc
        pages: dict[int, str] = {}
        with fitz.open(str(path)) as document:
            for index, page in enumerate(document, start=1):
                pages[index] = page.get_text()
        return RequirementDocument(path=path.as_posix(), text="\n".join(pages.values()), pages=pages)
