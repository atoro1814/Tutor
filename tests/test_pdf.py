import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from app.services.pdf_service import process_pdf_to_chunks


def main():
    pdf_path = "data/pdfs/guia_ejemplo.pdf"
    chunks = process_pdf_to_chunks(pdf_path)

    print(f"Total de fragmentos (chunks) generados: {len(chunks)}\n")

    for i, chunk in enumerate(chunks[:3], start=1):
        print(f"--- Chunk {i} ({len(chunk)} caracteres) ---")
        print(chunk)
        print()


if __name__ == "__main__":
    main()