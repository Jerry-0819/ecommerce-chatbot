from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable
from pypdf import PdfReader
import docx
from bs4 import BeautifulSoup


@dataclass(frozen=True)
class LoadedDoc:
    path: Path
    text: str


class FileStore:
    """
    Multi-format document loader for RAG.
    Supported: .txt, .md, .pdf, .docx, .html/.htm
    """

    def __init__(self, base_path: str, max_file_mb: int = 15):
        self.base = Path(base_path)
        self.max_bytes = max_file_mb * 1024 * 1024

        self._readers: dict[str, Callable[[Path], str]] = {
            ".txt": self._read_plain_text,
            ".md": self._read_plain_text,
            ".pdf": self._read_pdf,
            ".docx": self._read_docx,
            ".html": self._read_html,
            ".htm": self._read_html,
        }

    def iter_files(self) -> list[Path]:
        if not self.base.exists():
            return []

        files: list[Path] = []
        for p in self.base.rglob("*"):
            if not p.is_file():
                continue
            ext = p.suffix.lower()
            if ext in self._readers:
                try:
                    if p.stat().st_size <= self.max_bytes:
                        files.append(p)
                except OSError:
                    pass
        return files

    def load_docs(self) -> list[LoadedDoc]:
        out: list[LoadedDoc] = []
        for p in self.iter_files():
            try:
                text = self.read_text(p)
                text = (text or "").strip()
                if text:
                    out.append(LoadedDoc(path=p, text=text))
            except Exception:
                continue
        return out

    def read_text(self, path: Path) -> str:
        ext = path.suffix.lower()
        reader = self._readers.get(ext)
        if not reader:
            return ""
        return reader(path)


    def _read_plain_text(self, path: Path) -> str:
        return path.read_text(encoding="utf-8", errors="ignore")

    def _read_pdf(self, path: Path) -> str:
        reader = PdfReader(str(path))
        chunks: list[str] = []
        for page in reader.pages:
            t = page.extract_text() or ""
            if t.strip():
                chunks.append(t)
        return "\n".join(chunks)

    def _read_docx(self, path: Path) -> str:
        d = docx.Document(str(path))
        parts: list[str] = []
        for para in d.paragraphs:
            if para.text and para.text.strip():
                parts.append(para.text)
        return "\n".join(parts)

    def _read_html(self, path: Path) -> str:
        raw = path.read_text(encoding="utf-8", errors="ignore")
        soup = BeautifulSoup(raw, "lxml")
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        return soup.get_text(separator="\n")
