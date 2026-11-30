"""Load company documents and split them into searchable chunks."""
from dataclasses import dataclass
from pathlib import Path

SUPPORTED = {".txt", ".md", ".pdf"}


@dataclass
class Chunk:
    text: str
    source: str  # file name the chunk came from
    index: int   # position of the chunk inside that file


def read_file(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader  # only needed for PDF files
        return "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
    return path.read_text(encoding="utf-8")


def split_sections(text: str) -> list[str]:
    """Split a markdown document at '#' headings; each section keeps its heading."""
    sections, current = [], []
    for line in text.splitlines():
        if line.lstrip().startswith("#") and current:
            sections.append("\n".join(current).strip())
            current = []
        current.append(line.lstrip("# ").strip() if line.lstrip().startswith("#") else line)
    if current:
        sections.append("\n".join(current).strip())
    return [s for s in sections if s]


def split_text(text: str, max_chars: int = 600, overlap: int = 100) -> list[str]:
    """Split by headings, then pack paragraphs into chunks of ~max_chars.

    A small overlap keeps sentences that sit on a chunk boundary findable.
    """
    if "\n#" in text or text.lstrip().startswith("#"):
        return [c for s in split_sections(text) for c in split_text(s, max_chars, overlap)]
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks, current = [], ""
    for para in paragraphs:
        if len(current) + len(para) + 1 <= max_chars:
            current = f"{current}\n{para}".strip()
            continue
        if current:
            chunks.append(current)
        while len(para) > max_chars:  # very long paragraph: hard split
            chunks.append(para[:max_chars])
            para = para[max_chars - overlap:]
        current = para
    if current:
        chunks.append(current)
    return chunks


def load_folder(folder: str | Path) -> list[Chunk]:
    folder = Path(folder)
    chunks: list[Chunk] = []
    for path in sorted(folder.rglob("*")):
        if path.suffix.lower() not in SUPPORTED:
            continue
        for i, piece in enumerate(split_text(read_file(path))):
            chunks.append(Chunk(text=piece, source=path.name, index=i))
    if not chunks:
        raise ValueError(f"No .txt, .md or .pdf documents found in {folder}")
    return chunks
