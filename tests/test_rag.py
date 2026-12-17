import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from app.services.pdf_service import process_pdf_to_chunks
from app.services.rag_service import index_pdf_chunks, search_relevant_context


def main():
    pdf_path = "data/pdfs/guia_ejemplo.pdf"

    print("1. Extrayendo chunks del PDF...")
    chunks = process_pdf_to_chunks(pdf_path)

    # Tomamos los primeros 50 chunks para una prueba rápida
    sample_chunks = chunks[:50]
    total_indexed = index_pdf_chunks(sample_chunks, source_name="guia_ejemplo.pdf")
    print(f"   Se indexaron {total_indexed} chunks en ChromaDB (data/chroma_db).\n")

    pregunta = "¿Qué es un subespacio vectorial?"
    print(f"2. Buscando contexto relevante para: '{pregunta}'\n")
    resultados = search_relevant_context(pregunta, n_results=3)

    for i, doc in enumerate(resultados, start=1):
        print(f"--- Resultado {i} ---")
        print(doc)
        print()


if __name__ == "__main__":
    main()