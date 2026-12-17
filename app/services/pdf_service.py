from pathlib import Path
from pypdf import PdfReader


def extract_text_from_pdf(pdf_path: str) -> str:
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"No se encontró el archivo PDF en: {pdf_path}")

    reader = PdfReader(str(path))
    pages_text = []

    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text()
        if text:
            # Limpia espacios y saltos de línea excesivos
            clean_text = " ".join(text.split())
            pages_text.append(f"[Página {page_num}] {clean_text}")

    return "\n\n".join(pages_text)


def chunk_text(text: str, chunk_size: int = 600, overlap: int = 100) -> list[str]:
    if chunk_size <= overlap:
        raise ValueError("chunk_size debe ser mayor que overlap")

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += chunk_size - overlap

    return chunks


def process_pdf_to_chunks(pdf_path: str, chunk_size: int = 600, overlap: int = 100) -> list[str]:
    raw_text = extract_text_from_pdf(pdf_path)
    return chunk_text(raw_text, chunk_size=chunk_size, overlap=overlap)